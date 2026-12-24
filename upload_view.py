"""CSV Upload view for importing transactions matching the database schema."""
from enum import Enum
from pathlib import Path
from datetime import datetime
import csv
import os
import sqlite3
import uuid
import tkinter as tk
from tkinter import filedialog

from render_text import TextRenderer
from helpers import draw_rect, draw_texture, resource_path, calculate_text_width, get_offsets
from view_constants import ViewConstants
import gl_wrapper as gl


# Exact column order matching the `transactions` table in SQLite
TRANSACTION_COLUMNS = [
    "transaction_id",
    "account_id",
    "amount",
    "iso_currency_code",
    "unofficial_currency_code",
    "date",
    "authorized_date",
    "datetime",
    "authorized_datetime",
    "pending",
    "pending_transaction_id",
    "merchant_name",
    "merchant_entity_id",
    "location_address",
    "location_city",
    "location_region",
    "location_postal_code",
    "location_country",
    "location_lat",
    "location_lon",
    "location_store_number",
    "payment_meta_reference_number",
    "payment_meta_ppd_id",
    "payment_meta_payee",
    "payment_meta_payer",
    "payment_meta_payment_method",
    "payment_meta_payment_processor",
    "category_primary",
    "category_detailed",
    "category_confidence_level",
    "payment_channel",
    "transaction_code",
]

REQUIRED_COLUMNS = ["merchant_name", "date", "amount", "category_primary"]
FLOAT_COLUMNS = {"amount", "location_lat", "location_lon"}
DATE_COLUMNS = {"date", "authorized_date"}


class UploadConstants(Enum):
    """Layout and styling constants for the CSV Upload view."""

    START_X_OFFSET = 80
    CONTENT_WIDTH = 720

    # Card & Title
    TITLE_Y = 35
    TITLE_SIZE = 28
    TITLE_TEXT = "Upload Transactions CSV"

    SUBTITLE_Y = 82
    SUBTITLE_SIZE = 13
    SUBTITLE_TEXT = "Import a CSV file matching the transactions database schema."

    # File panel
    PANEL_Y = 122
    PANEL_HEIGHT = 92
    PANEL_BG = (0.96, 0.97, 0.98, 1.0)
    PANEL_BORDER = (0.85, 0.88, 0.91, 1.0)

    # Buttons
    BTN_Y = 232
    BTN_HEIGHT = 44
    BTN_SPACING = 16
    SELECT_BTN_WIDTH = 205
    UPLOAD_BTN_WIDTH = 230
    TEMPLATE_BTN_WIDTH = 225
    BTN_TEXT_SIZE = 18
    BTN_TEXT_THICKNESS = 5
    BTN_SHADOW_COLOR = (32, 130, 115, 255)  # Toned-down bohemian teal

    # Status banner
    STATUS_Y = 296
    STATUS_HEIGHT = 64
    STATUS_SIZE = 13

    # Schema guide section
    SCHEMA_TITLE_Y = 384
    SCHEMA_TITLE_SIZE = 16
    SCHEMA_LIST_Y = 416
    SCHEMA_TEXT_SIZE = 11
    SCHEMA_LINE_HEIGHT = 18

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (100, 116, 139, 255)
    TEXT_SUCCESS = (22, 121, 56, 255)
    TEXT_ERROR = (185, 28, 28, 255)
    TEXT_WARNING = (161, 98, 7, 255)
    WHITE_TEXT = (255, 255, 255, 255)

    # Normalized RGBA for draw_rect
    BTN_PRIMARY = (32 / 255, 130 / 255, 115 / 255, 1.0)      # Bohemian teal
    BTN_PRIMARY_HOVER = (24 / 255, 108 / 255, 95 / 255, 1.0)
    BTN_UPLOAD = (21 / 255, 101 / 255, 192 / 255, 1.0)       # Blue
    BTN_UPLOAD_HOVER = (30 / 255, 120 / 255, 220 / 255, 1.0)
    BTN_DISABLED = (0.72, 0.75, 0.78, 1.0)
    BTN_SECONDARY = (0.91, 0.93, 0.95, 1.0)
    BTN_SECONDARY_HOVER = (0.84, 0.87, 0.90, 1.0)

    STATUS_BG_INFO = (0.94, 0.96, 0.99, 1.0)
    STATUS_BG_SUCCESS = (0.92, 0.98, 0.94, 1.0)
    STATUS_BG_ERROR = (0.99, 0.93, 0.93, 1.0)
    STATUS_BG_WARNING = (0.99, 0.97, 0.90, 1.0)

    # Back button
    BACK_BTN_X_OFFSET = 16
    BACK_BTN_Y_OFFSET = 16
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "WELCOME"


def _default_db_path() -> Path:
    """Return the active transactions database path used by MockDataSource."""
    appdata = Path(os.getenv("APPDATA", ""))
    db_dir = appdata / "budget_app"
    db_dir.mkdir(parents=True, exist_ok=True)
    return db_dir / "from_plaid.db"


def _ensure_transactions_table(conn: sqlite3.Connection) -> None:
    """Create the transactions table if it does not already exist."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,
            amount REAL NOT NULL,
            iso_currency_code TEXT,
            unofficial_currency_code TEXT,
            date TEXT NOT NULL,
            authorized_date TEXT,
            datetime TEXT,
            authorized_datetime TEXT,
            pending INTEGER NOT NULL DEFAULT 0,
            pending_transaction_id TEXT,
            merchant_name TEXT,
            merchant_entity_id TEXT,
            location_address TEXT,
            location_city TEXT,
            location_region TEXT,
            location_postal_code TEXT,
            location_country TEXT,
            location_lat REAL,
            location_lon REAL,
            location_store_number TEXT,
            payment_meta_reference_number TEXT,
            payment_meta_ppd_id TEXT,
            payment_meta_payee TEXT,
            payment_meta_payer TEXT,
            payment_meta_payment_method TEXT,
            payment_meta_payment_processor TEXT,
            category_primary TEXT,
            category_detailed TEXT,
            category_confidence_level TEXT,
            payment_channel TEXT,
            transaction_code TEXT
        )
    """)


def _get_table_columns(db_path: Path) -> list:
    """Return the actual column names of the transactions table."""
    if not db_path.exists():
        return list(TRANSACTION_COLUMNS)
    conn = sqlite3.connect(str(db_path))
    try:
        _ensure_transactions_table(conn)
        cur = conn.execute("PRAGMA table_info(transactions)")
        cols = [row[1] for row in cur.fetchall()]
        return cols if cols else list(TRANSACTION_COLUMNS)
    finally:
        conn.close()


def _parse_date(value: str) -> str:
    """Normalize a date string to YYYY-MM-DD."""
    raw = (value or "").strip()
    if not raw:
        return ""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Invalid date '{raw}' (expected YYYY-MM-DD)")


def _parse_pending(value: str) -> int:
    """Normalize a pending status field to 0 or 1."""
    raw = (value or "").strip().lower()
    if raw in ("1", "true", "yes", "pending"):
        return 1
    if raw in ("", "0", "false", "no", "posted"):
        return 0
    raise ValueError(f"Invalid pending value '{value}'")


class UploadView:
    """View for selecting, validating, and uploading a transactions CSV."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None, db_path=None):
        self.background = background
        self.text_renderer = TextRenderer()
        self.db_path = Path(db_path) if db_path else _default_db_path()
        self.schema_columns = _get_table_columns(self.db_path)

        # File and validation state
        self.selected_file = None
        self.csv_headers = []
        self.csv_row_count = 0
        self.validation_ok = False
        self.status_message = ""
        self.status_detail = ""
        self.status_level = "info"  # info | success | warning | error

        # Hover states
        self.hover_select = False
        self.hover_upload = False
        self.hover_template = False

        # Back button (kept subtle in top-left of card)
        self.back_btn_texture = gl.load_texture(
            resource_path(UploadConstants.BACK_BTN_ICON.value),
            transpose=True,
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + UploadConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = UploadConstants.BACK_BTN_Y_OFFSET.value

        # Layout coordinates
        base_x = ViewConstants.CARD_X.value + UploadConstants.START_X_OFFSET.value
        btn_y = ViewConstants.CARD_Y.value + UploadConstants.BTN_Y.value

        self.select_btn = (
            base_x,
            btn_y,
            UploadConstants.SELECT_BTN_WIDTH.value,
            UploadConstants.BTN_HEIGHT.value,
        )
        self.upload_btn = (
            base_x + UploadConstants.SELECT_BTN_WIDTH.value + UploadConstants.BTN_SPACING.value,
            btn_y,
            UploadConstants.UPLOAD_BTN_WIDTH.value,
            UploadConstants.BTN_HEIGHT.value,
        )
        self.template_btn = (
            self.upload_btn[0] + UploadConstants.UPLOAD_BTN_WIDTH.value + UploadConstants.BTN_SPACING.value,
            btn_y,
            UploadConstants.TEMPLATE_BTN_WIDTH.value,
            UploadConstants.BTN_HEIGHT.value,
        )

    # ------------------------------------------------------------------
    # CSV validation & import logic
    # ------------------------------------------------------------------

    def validate_csv(self, file_path: str) -> None:
        """Read and validate CSV headers against the transactions schema."""
        self.selected_file = file_path
        self.csv_headers = []
        self.csv_row_count = 0
        self.validation_ok = False

        try:
            with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    self.status_level = "error"
                    self.status_message = "CSV file has no header row."
                    self.status_detail = "Click 'Save CSV Template' for the required format."
                    return

                headers = [h.strip() for h in reader.fieldnames if h is not None]
                self.csv_headers = headers
                allowed = set(self.schema_columns)

                missing_required = [c for c in REQUIRED_COLUMNS if c not in headers]
                unknown_cols = [c for c in headers if c not in allowed]

                rows = list(reader)
                self.csv_row_count = len(rows)

                if missing_required:
                    self.status_level = "error"
                    self.status_message = f"Missing required columns: {', '.join(missing_required)}"
                    self.status_detail = "CSV must match the transactions table columns."
                    return

                if unknown_cols:
                    preview = ", ".join(unknown_cols[:4])
                    if len(unknown_cols) > 4:
                        preview += f" (+{len(unknown_cols) - 4} more)"
                    self.status_level = "error"
                    self.status_message = f"Unknown columns not in transactions table: {preview}"
                    self.status_detail = "Rename or remove extra columns, or use the CSV template."
                    return

                self.validation_ok = True
                if self.csv_row_count == 0:
                    self.status_level = "warning"
                    self.status_message = "Headers match schema, but the file has 0 data rows."
                    self.status_detail = "Add transactions below the header row before uploading."
                else:
                    self.status_level = "success"
                    self.status_message = (
                        f"Ready to upload: {self.csv_row_count} row(s), {len(headers)} matching column(s)."
                    )
                    self.status_detail = "Click 'Upload to Database' to import these transactions."
        except Exception as exc:
            self.status_level = "error"
            self.status_message = f"Could not read CSV file: {exc}"
            self.status_detail = "Make sure the file is a valid UTF-8 CSV."

    def import_csv(self) -> None:
        """Import validated CSV rows into the SQLite transactions table."""
        if not self.selected_file or not self.validation_ok:
            return

        inserted = 0
        errors = 0
        first_error = ""

        conn = sqlite3.connect(str(self.db_path))
        try:
            _ensure_transactions_table(conn)
            cur = conn.cursor()

            with open(self.selected_file, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                # Normalize header whitespace
                cols = [c.strip() for c in reader.fieldnames if c is not None]
                insert_cols = list(self.schema_columns)
                placeholders = ", ".join(["?"] * len(insert_cols))
                col_sql = ", ".join(insert_cols)

                for line_num, raw_row in enumerate(reader, start=2):
                    row = {k.strip(): (v.strip() if isinstance(v, str) else v) for k, v in raw_row.items() if k}
                    try:
                        # Skip completely empty rows
                        if not any(v for v in row.values()):
                            continue

                        # Required fields (matching expenses view columns)
                        merchant_name = row.get("merchant_name", "")
                        if not merchant_name:
                            raise ValueError("merchant_name is required")

                        date_val = _parse_date(row.get("date", ""))
                        if not date_val:
                            raise ValueError("date is required")

                        amount_raw = row.get("amount", "")
                        if amount_raw == "":
                            raise ValueError("amount is required")
                        amount = float(amount_raw)

                        category_primary = row.get("category_primary", "")
                        if not category_primary:
                            raise ValueError("category_primary is required")

                        # Defaults for database NOT NULL / PRIMARY KEY columns
                        account_id = row.get("account_id") or "csv_upload"
                        txn_id = row.get("transaction_id") or str(uuid.uuid4())

                        values = []
                        for col in insert_cols:
                            if col == "transaction_id":
                                values.append(txn_id)
                            elif col == "account_id":
                                values.append(account_id)
                            elif col == "merchant_name":
                                values.append(merchant_name)
                            elif col == "amount":
                                values.append(amount)
                            elif col == "date":
                                values.append(date_val)
                            elif col == "category_primary":
                                values.append(category_primary)
                            elif col == "pending":
                                values.append(_parse_pending(row.get("pending", "")))
                            elif col in DATE_COLUMNS:
                                parsed = _parse_date(row.get(col, ""))
                                values.append(parsed or None)
                            elif col in FLOAT_COLUMNS:
                                raw_num = row.get(col, "")
                                values.append(float(raw_num) if raw_num not in (None, "") else None)
                            else:
                                raw_val = row.get(col, "")
                                values.append(raw_val if raw_val != "" else None)

                        cur.execute(
                            f"INSERT INTO transactions ({col_sql}) VALUES ({placeholders})",
                            values,
                        )
                        inserted += 1
                    except Exception as row_exc:
                        errors += 1
                        if not first_error:
                            first_error = f"Row {line_num}: {row_exc}"

            conn.commit()
        finally:
            conn.close()

        if errors == 0:
            self.status_level = "success"
            self.status_message = f"Import complete: {inserted} inserted."
            self.status_detail = f"Database: {self.db_path}"
        else:
            self.status_level = "warning" if inserted > 0 else "error"
            self.status_message = f"Import finished: {inserted} inserted, {errors} error(s)."
            self.status_detail = first_error

    def _choose_csv_file(self) -> None:
        """Open a native file picker to select a CSV file."""
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        try:
            file_path = filedialog.askopenfilename(
                title="Select Transactions CSV",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            )
        finally:
            root.destroy()

        if file_path:
            self.validate_csv(file_path)

    def _save_csv_template(self) -> None:
        """Save an empty CSV template with the exact transactions table columns."""
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        try:
            save_path = filedialog.asksaveasfilename(
                title="Save Transactions CSV Template",
                defaultextension=".csv",
                initialfile="transactions_template.csv",
                filetypes=[("CSV files", "*.csv")],
            )
        finally:
            root.destroy()

        if not save_path:
            return

        try:
            with open(save_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(self.schema_columns)
            self.status_level = "info"
            self.status_message = f"Saved CSV template with {len(self.schema_columns)} columns."
            self.status_detail = save_path
        except Exception as exc:
            self.status_level = "error"
            self.status_message = f"Could not save template: {exc}"
            self.status_detail = ""

    # ------------------------------------------------------------------
    # Rendering helpers
    # ------------------------------------------------------------------

    def _draw_text(self, text: str, x: float, y: float, size: int, color: tuple) -> None:
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, size)
        self.text_renderer.draw_text_over_image(
            text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            color,
        )

    def _draw_button(self, rect: tuple, label: str, bg: tuple, text_color: tuple, shadow_color: tuple = None) -> None:
        x, y, w, h = rect
        draw_rect(x, y, w, h, bg)
        text_size = UploadConstants.BTN_TEXT_SIZE.value
        font_type = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
        text_width = calculate_text_width(label, text_size, font_type)
        base_x = x + w / 2 - text_width / 2
        base_y = y + h / 2 - text_size / 2

        if shadow_color is not None:
            offsets = get_offsets(UploadConstants.BTN_TEXT_THICKNESS.value)
            for dx, dy in offsets[1:]:
                self._draw_text(label, base_x + dx, base_y + dy, text_size, shadow_color)

        self._draw_text(label, base_x, base_y, text_size, text_color)

    def _point_in_rect(self, x: float, y: float, rect: tuple) -> bool:
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    # ------------------------------------------------------------------
    # View interface expected by App / ViewManager
    # ------------------------------------------------------------------

    def draw(self):
        """Render the Upload Transactions CSV view."""
        # Card background
        draw_rect(
            ViewConstants.CARD_X.value,
            ViewConstants.CARD_Y.value,
            ViewConstants.CARD_WIDTH.value,
            self.get_content_height(),
            ViewConstants.CARD_BG.value,
        )

        # Back button
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            UploadConstants.BACK_BTN_WIDTH.value,
            UploadConstants.BACK_BTN_HEIGHT.value,
        )

        base_x = ViewConstants.CARD_X.value + UploadConstants.START_X_OFFSET.value
        card_y = ViewConstants.CARD_Y.value
        content_w = UploadConstants.CONTENT_WIDTH.value

        # Title & Subtitle
        self._draw_text(
            UploadConstants.TITLE_TEXT.value,
            base_x,
            card_y + UploadConstants.TITLE_Y.value,
            UploadConstants.TITLE_SIZE.value,
            UploadConstants.TEXT_PRIMARY.value,
        )
        self._draw_text(
            UploadConstants.SUBTITLE_TEXT.value,
            base_x,
            card_y + UploadConstants.SUBTITLE_Y.value,
            UploadConstants.SUBTITLE_SIZE.value,
            UploadConstants.TEXT_SECONDARY.value,
        )

        # Selected file panel
        panel_y = card_y + UploadConstants.PANEL_Y.value
        draw_rect(base_x, panel_y, content_w, UploadConstants.PANEL_HEIGHT.value, UploadConstants.PANEL_BORDER.value)
        draw_rect(
            base_x + 1,
            panel_y + 1,
            content_w - 2,
            UploadConstants.PANEL_HEIGHT.value - 2,
            UploadConstants.PANEL_BG.value,
        )

        self._draw_text("Selected CSV File", base_x + 16, panel_y + 14, 12, UploadConstants.TEXT_SECONDARY.value)
        if self.selected_file:
            display_name = Path(self.selected_file).name
            self._draw_text(display_name, base_x + 16, panel_y + 38, 15, UploadConstants.TEXT_PRIMARY.value)
            info_line = f"{self.csv_row_count} row(s)  |  {len(self.csv_headers)} column(s)"
            self._draw_text(info_line, base_x + 16, panel_y + 64, 12, UploadConstants.TEXT_SECONDARY.value)
        else:
            self._draw_text(
                "No file selected yet. Click 'Choose CSV File' below.",
                base_x + 16,
                panel_y + 42,
                14,
                UploadConstants.TEXT_SECONDARY.value,
            )

        # Action buttons
        select_bg = (
            UploadConstants.BTN_PRIMARY_HOVER.value if self.hover_select else UploadConstants.BTN_PRIMARY.value
        )
        self._draw_button(
            self.select_btn,
            "Choose CSV File",
            select_bg,
            UploadConstants.WHITE_TEXT.value,
            UploadConstants.BTN_SHADOW_COLOR.value,
        )

        if self.validation_ok and self.csv_row_count > 0:
            upload_bg = (
                UploadConstants.BTN_UPLOAD_HOVER.value if self.hover_upload else UploadConstants.BTN_UPLOAD.value
            )
        else:
            upload_bg = UploadConstants.BTN_DISABLED.value
        self._draw_button(
            self.upload_btn,
            "Upload to Database",
            upload_bg,
            UploadConstants.WHITE_TEXT.value,
            UploadConstants.BTN_SHADOW_COLOR.value,
        )

        template_bg = (
            UploadConstants.BTN_SECONDARY_HOVER.value
            if self.hover_template
            else UploadConstants.BTN_SECONDARY.value
        )
        self._draw_button(
            self.template_btn,
            "Save CSV Template",
            template_bg,
            UploadConstants.TEXT_PRIMARY.value,
        )

        # Status banner
        if self.status_message:
            status_y = card_y + UploadConstants.STATUS_Y.value
            if self.status_level == "success":
                s_bg = UploadConstants.STATUS_BG_SUCCESS.value
                s_fg = UploadConstants.TEXT_SUCCESS.value
            elif self.status_level == "error":
                s_bg = UploadConstants.STATUS_BG_ERROR.value
                s_fg = UploadConstants.TEXT_ERROR.value
            elif self.status_level == "warning":
                s_bg = UploadConstants.STATUS_BG_WARNING.value
                s_fg = UploadConstants.TEXT_WARNING.value
            else:
                s_bg = UploadConstants.STATUS_BG_INFO.value
                s_fg = UploadConstants.TEXT_PRIMARY.value

            draw_rect(base_x, status_y, content_w, UploadConstants.STATUS_HEIGHT.value, s_bg)
            self._draw_text(
                self.status_message[:95],
                base_x + 14,
                status_y + 12,
                UploadConstants.STATUS_SIZE.value,
                s_fg,
            )
            if self.status_detail:
                self._draw_text(
                    self.status_detail[:105],
                    base_x + 14,
                    status_y + 36,
                    11,
                    UploadConstants.TEXT_SECONDARY.value,
                )

        # Database schema reference
        schema_title_y = card_y + UploadConstants.SCHEMA_TITLE_Y.value
        self._draw_text(
            f"Expected CSV Columns (transactions table - {len(self.schema_columns)} columns)",
            base_x,
            schema_title_y,
            UploadConstants.SCHEMA_TITLE_SIZE.value,
            UploadConstants.TEXT_PRIMARY.value,
        )

        y = card_y + UploadConstants.SCHEMA_LIST_Y.value
        self._draw_text(
            "Required: merchant_name, date (YYYY-MM-DD), amount, category_primary   |   others optional",
            base_x,
            y,
            11,
            UploadConstants.TEXT_SECONDARY.value,
        )
        y += 24

        # Display all schema columns in 3 neat columns
        col_width = content_w // 3
        per_col = (len(self.schema_columns) + 2) // 3
        for idx, col_name in enumerate(self.schema_columns):
            col_idx = idx // per_col
            row_idx = idx % per_col
            cx = base_x + (col_idx * col_width)
            cy = y + (row_idx * UploadConstants.SCHEMA_LINE_HEIGHT.value)
            marker = "*" if col_name in REQUIRED_COLUMNS else " "
            color = UploadConstants.TEXT_PRIMARY.value if col_name in REQUIRED_COLUMNS else UploadConstants.TEXT_SECONDARY.value
            self._draw_text(f"{marker} {col_name}", cx, cy, UploadConstants.SCHEMA_TEXT_SIZE.value, color)

    def get_content_height(self) -> float:
        """Total height for scrolling."""
        per_col = (len(self.schema_columns) + 2) // 3
        return (
            UploadConstants.SCHEMA_LIST_Y.value
            + 24
            + (per_col * UploadConstants.SCHEMA_LINE_HEIGHT.value)
            + 40
        )

    def handle_click(self, x: float, y: float):
        """Handle mouse clicks inside the Upload view."""
        if (
            self.back_btn_x <= x <= self.back_btn_x + UploadConstants.BACK_BTN_WIDTH.value
            and self.back_btn_y <= y <= self.back_btn_y + UploadConstants.BACK_BTN_HEIGHT.value
        ):
            return UploadConstants.BACK_BTN_DEST.value

        if self._point_in_rect(x, y, self.select_btn):
            self._choose_csv_file()
            return None

        if self._point_in_rect(x, y, self.upload_btn):
            if self.validation_ok and self.csv_row_count > 0:
                self.import_csv()
            elif not self.selected_file:
                self.status_level = "info"
                self.status_message = "Please choose a CSV file first."
                self.status_detail = ""
            return None

        if self._point_in_rect(x, y, self.template_btn):
            self._save_csv_template()
            return None

        return None

    def handle_mouse_move(self, x: float, y: float):
        """Update button hover states."""
        self.hover_select = self._point_in_rect(x, y, self.select_btn)
        self.hover_upload = self._point_in_rect(x, y, self.upload_btn)
        self.hover_template = self._point_in_rect(x, y, self.template_btn)

    def handle_scroll(self, yoffset: float):
        """Scroll events handled by App."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Keyboard input not needed on this view."""
        pass
