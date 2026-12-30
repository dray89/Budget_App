import calendar
import sqlite3
from enum import Enum
from datetime import datetime, timedelta
from render_text import TextRenderer
from helpers import draw_rect, draw_button_cutout, calculate_text_width, calculate_text_size_for_width
from view_constants import ViewConstants
from textbox import TextBox
from dropdown import Dropdown
from mock_data_source import MockDataSource
from column_names import DBColumnNames
from planned_transaction_repository import Recurrence


class BulkTransactionEntryConstants(Enum):
    """Bulk transaction entry screen configuration constants."""

    # Layout
    START_X_OFFSET = 30
    START_Y = 40

    # Title
    TITLE_TEXT = "Bulk Add Planned Transactions"
    TITLE_SIZE = 28
    TITLE_BOTTOM_MARGIN = 22

    # Table
    HEADER_HEIGHT = 28
    HEADER_TEXT_SIZE = 12
    ROW_HEIGHT = 34
    ROW_SPACING = 6
    COLUMN_PADDING = 4

    # Column width percentages (must add up to 1.0)
    COL_DATE_PERCENT = 0.12
    COL_TYPE_PERCENT = 0.12
    COL_MERCHANT_PERCENT = 0.19
    COL_AMOUNT_PERCENT = 0.10
    COL_CATEGORY_PERCENT = 0.18
    COL_RECURRENCE_PERCENT = 0.12
    COL_END_DATE_PERCENT = 0.12
    COL_REMOVE_PERCENT = 0.05

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (100, 116, 139, 255)
    TEXT_SUCCESS = (22, 121, 56, 255)
    TEXT_ERROR = (185, 28, 28, 255)
    HEADER_BG = (0.94, 0.96, 0.98, 1.0)

    # Buttons
    ADD_ROW_BTN_WIDTH = 130
    ADD_ROW_BTN_HEIGHT = 40
    ADD_ROW_BTN_TEXT = "Add Row"
    ADD_ROW_BTN_TEXT_SIZE = 15
    ADD_ROW_BTN_TEXT_COLOR = (255, 255, 255, 255)
    ADD_ROW_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta
    ADD_ROW_BTN_MARGIN_TOP = 20

    SAVE_BTN_WIDTH = 130
    SAVE_BTN_HEIGHT = 40
    SAVE_BTN_TEXT = "Save All"
    SAVE_BTN_TEXT_SIZE = 15
    SAVE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    SAVE_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta
    SAVE_BTN_MARGIN_LEFT = 15

    BACK_BTN_WIDTH = 100
    BACK_BTN_HEIGHT = 40
    BACK_BTN_TEXT = "Back"
    BACK_BTN_TEXT_SIZE = 15
    BACK_BTN_TEXT_COLOR = (255, 255, 255, 255)
    BACK_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta
    BACK_BTN_MARGIN_LEFT = 15

    REMOVE_BTN_TEXT = "X"
    REMOVE_BTN_TEXT_SIZE = 13
    REMOVE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    REMOVE_BTN_SHADOW_COLOR = (130, 50, 30, 255)  # Reddish-orange / terracotta

    BOTTOM_PADDING = 180
    STATUS_MARGIN_TOP = 16

    # Placeholder text
    PLACEHOLDER_DATE = "YYYY-MM-DD"
    PLACEHOLDER_MERCHANT = "Merchant name"
    PLACEHOLDER_AMOUNT = "0.00"
    PLACEHOLDER_END_DATE = "Optional"


COLUMN_LABELS = {
    DBColumnNames.DATE.value: "Date",
    "txn_type": "Type",
    DBColumnNames.MERCHANT_NAME.value: "Merchant",
    DBColumnNames.AMOUNT.value: "Amount",
    DBColumnNames.CATEGORY_PRIMARY.value: "Category",
    DBColumnNames.RECURRENCE.value: "Recurrence",
    DBColumnNames.END_DATE.value: "End Date",
    "remove_btn": "",
}


def _parse_date(value: str) -> str:
    """Parse common date formats into ISO YYYY-MM-DD."""
    raw = (value or "").strip()
    if not raw:
        return ""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Invalid date '{raw}' (use YYYY-MM-DD or MM/DD/YYYY)")


def _expand_recurrence_dates(
    start_date_str: str,
    recurrence: str,
    end_date_str: str = None,
    max_occurrences: int = 1000,
) -> list:
    """Return ISO YYYY-MM-DD dates for a planned transaction and its recurrence.

    If end_date_str is omitted for a recurring transaction, defaults to 1 year
    from start_date_str.
    """
    rec = (recurrence or "once").strip().lower()
    start_dt = datetime.strptime(start_date_str, "%Y-%m-%d").date()

    if rec == Recurrence.ONCE.value:
        return [start_date_str]

    if end_date_str:
        end_dt = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        if end_dt < start_dt:
            raise ValueError("end_date cannot be before date")
    else:
        end_dt = start_dt + timedelta(days=365)

    dates = []
    anchor_day = start_dt.day
    current = start_dt
    step = 0

    while current <= end_dt and len(dates) < max_occurrences:
        dates.append(current.strftime("%Y-%m-%d"))
        step += 1

        if rec == Recurrence.DAILY.value:
            current = start_dt + timedelta(days=step)
        elif rec == Recurrence.WEEKLY.value:
            current = start_dt + timedelta(weeks=step)
        elif rec == Recurrence.MONTHLY.value:
            total_months = (start_dt.month - 1) + step
            year = start_dt.year + total_months // 12
            month = (total_months % 12) + 1
            last_day = calendar.monthrange(year, month)[1]
            current = current.replace(year=year, month=month, day=min(anchor_day, last_day))
        elif rec == Recurrence.YEARLY.value:
            year = start_dt.year + step
            last_day = calendar.monthrange(year, start_dt.month)[1]
            current = current.replace(year=year, month=start_dt.month, day=min(anchor_day, last_day))
        else:
            break

    return dates


class BulkTransactionEntry:
    """Spreadsheet-style bulk planned transaction entry view."""

    pending_edit_ids = []

    def __init__(self, background=None):
        self.background = background
        self.base_x = ViewConstants.CARD_X.value + BulkTransactionEntryConstants.START_X_OFFSET.value
        self.text_renderer = TextRenderer()
        self.start_y = BulkTransactionEntryConstants.START_Y.value

        # Pop any planned transaction IDs passed from Add Planned -> Edit
        edit_ids = list(BulkTransactionEntry.pending_edit_ids)
        BulkTransactionEntry.pending_edit_ids = []
        self.is_edit_mode = bool(edit_ids)
        self.editing_ids = []
        self.custom_category_inputs = []

        # Load categories, transaction types, and recurrence options
        self.categories = self.load_categories()
        self.type_options = ["Income", "Expenses", "Transfers"]
        self.recurrence_options = [r.value.title() for r in Recurrence]

        # Status feedback
        self.status_message = ""
        self.status_is_error = False

        # Button bounds
        self.add_row_btn_bounds = None
        self.save_btn_bounds = None
        self.back_btn_bounds = None
        self.remove_btn_bounds = []

        # Cache placeholder text size
        self._cached_placeholder_text_size = None

        # Build column definitions ONCE so widget state persists across frames
        self.headers = self.get_headers()
        self.num_rows = 0

        if self.is_edit_mode:
            repo = self.repository
            loaded_any = False
            for db_id in edit_ids:
                record = repo.get_by_id(db_id)
                if record:
                    self.add_empty_row(record=record)
                    loaded_any = True
            if not loaded_any:
                self.is_edit_mode = False
                self.add_empty_row()
        else:
            self.add_empty_row()

    def load_categories(self):
        """Load unique primary categories from transactions, safely skipping blanks/NaN."""
        data_source = MockDataSource()
        df = data_source.transactions
        if df.empty or DBColumnNames.CATEGORY_PRIMARY.value not in df.columns:
            return ["Other"]

        raw = df[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist()
        categories = [c.replace("_", " ").title() for c in raw if isinstance(c, str) and c.strip()]
        categories = sorted(set(categories))
        if "Other" not in categories:
            categories.append("Other")
        return categories

    @property
    def table_width(self):
        return ViewConstants.CARD_WIDTH.value - (BulkTransactionEntryConstants.START_X_OFFSET.value * 2)

    @property
    def repository(self):
        """Get planned transaction repository."""
        return MockDataSource().planned_transaction_repo

    @property
    def placeholder_text_size(self):
        if self._cached_placeholder_text_size is None:
            sizes = []
            font = self.text_renderer.get_font(
                ViewConstants.FONT_TYPE.value,
                BulkTransactionEntryConstants.TITLE_SIZE.value,
            )
            for header, info in self.headers.items():
                if header != "remove_btn" and info["placeholder_text"] is not None:
                    usable_w = max(40, info["width"] - 14)
                    placeholder_size = calculate_text_size_for_width(info["placeholder_text"], usable_w, font)
                    sizes.append(placeholder_size)
            self._cached_placeholder_text_size = max(10, min(12, min(sizes) - 1)) if sizes else 11
        return self._cached_placeholder_text_size

    def get_headers(self):
        """Return column configuration dictionary (called once at init)."""
        w = self.table_width
        pad = BulkTransactionEntryConstants.COLUMN_PADDING.value
        usable = w - (pad * 7)
        return {
            DBColumnNames.DATE.value: {
                "width": usable * BulkTransactionEntryConstants.COL_DATE_PERCENT.value,
                "func": TextBox,
                "param": None,
                "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_DATE.value,
                "data": [],
            },
            "txn_type": {
                "width": usable * BulkTransactionEntryConstants.COL_TYPE_PERCENT.value,
                "func": Dropdown,
                "param": self.type_options,
                "placeholder_text": None,
                "data": [],
            },
            DBColumnNames.MERCHANT_NAME.value: {
                "width": usable * BulkTransactionEntryConstants.COL_MERCHANT_PERCENT.value,
                "func": TextBox,
                "param": None,
                "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_MERCHANT.value,
                "data": [],
            },
            DBColumnNames.AMOUNT.value: {
                "width": usable * BulkTransactionEntryConstants.COL_AMOUNT_PERCENT.value,
                "func": TextBox,
                "param": None,
                "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_AMOUNT.value,
                "data": [],
            },
            DBColumnNames.CATEGORY_PRIMARY.value: {
                "width": usable * BulkTransactionEntryConstants.COL_CATEGORY_PERCENT.value,
                "func": Dropdown,
                "param": self.categories,
                "placeholder_text": None,
                "data": [],
            },
            DBColumnNames.RECURRENCE.value: {
                "width": usable * BulkTransactionEntryConstants.COL_RECURRENCE_PERCENT.value,
                "func": Dropdown,
                "param": self.recurrence_options,
                "placeholder_text": None,
                "data": [],
            },
            DBColumnNames.END_DATE.value: {
                "width": usable * BulkTransactionEntryConstants.COL_END_DATE_PERCENT.value,
                "func": TextBox,
                "param": None,
                "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_END_DATE.value,
                "data": [],
            },
            "remove_btn": {
                "width": max(28, usable * BulkTransactionEntryConstants.COL_REMOVE_PERCENT.value),
                "func": None,
                "param": None,
                "placeholder_text": None,
                "data": [],
            },
        }

    def add_empty_row(self, record=None):
        """Append an input row of TextBox/Dropdown widgets, optionally pre-filled from record."""
        input_height = BulkTransactionEntryConstants.ROW_HEIGHT.value
        current_x = self.base_x
        text_size = self.placeholder_text_size

        for key, value in self.headers.items():
            if value["func"] == Dropdown:
                options = list(value["param"])
                selected_idx = 0
                if record is not None:
                    if key == "txn_type":
                        rec_cat = str(record.get(DBColumnNames.CATEGORY_PRIMARY.value) or "").lower()
                        rec_amt = float(record.get(DBColumnNames.AMOUNT.value) or 0)
                        if "transfer" in rec_cat:
                            selected_idx = options.index("Transfers")
                        elif rec_amt < 0:
                            selected_idx = options.index("Expenses")
                        else:
                            selected_idx = options.index("Income")
                    else:
                        raw_val = record.get(key)
                        if raw_val:
                            val_str = str(raw_val).strip()
                            lower_opts = [o.lower() for o in options]
                            if val_str.lower() in lower_opts:
                                selected_idx = lower_opts.index(val_str.lower())
                            else:
                                options.append(val_str)
                                selected_idx = len(options) - 1
                widget = Dropdown(
                    current_x,
                    0,
                    value["width"],
                    options,
                    selected_idx,
                    height=input_height,
                    text_size=text_size,
                )
                value["data"].append(widget)
            elif value["func"] == TextBox:
                initial_val = ""
                if record is not None:
                    raw_val = record.get(key)
                    if raw_val is not None:
                        initial_val = str(raw_val)
                widget = TextBox(
                    current_x,
                    0,
                    value["width"],
                    placeholder=value["placeholder_text"],
                    initial_value=initial_val,
                    height=input_height,
                    text_size=text_size,
                )
                value["data"].append(widget)

            current_x += value["width"] + BulkTransactionEntryConstants.COLUMN_PADDING.value

        cat_width = self.headers[DBColumnNames.CATEGORY_PRIMARY.value]["width"]
        self.custom_category_inputs.append(
            TextBox(
                0,
                0,
                cat_width,
                placeholder="New category...",
                initial_value="",
                height=input_height,
                text_size=text_size,
            )
        )
        self.editing_ids.append(record.get("id") if record else None)
        self.num_rows += 1

    def _is_custom_category(self, row_idx: int) -> bool:
        """Return True when row_idx has 'Other' selected in the Category dropdown."""
        cat_widgets = self.headers[DBColumnNames.CATEGORY_PRIMARY.value]["data"]
        if row_idx < len(cat_widgets):
            return (cat_widgets[row_idx].get_selected_value() or "").strip().lower() == "other"
        return False

    def remove_row(self, index):
        """Remove a transaction row by index (keeping at least 1 row)."""
        if self.num_rows <= 1 or index < 0 or index >= self.num_rows:
            return
        for key, value in self.headers.items():
            if index < len(value["data"]):
                value["data"].pop(index)
        if index < len(self.custom_category_inputs):
            self.custom_category_inputs.pop(index)
        if index < len(self.editing_ids):
            self.editing_ids.pop(index)
        self.num_rows -= 1

    def draw_title(self):
        """Draw the view title."""
        title = "Edit Planned Transactions" if self.is_edit_mode else BulkTransactionEntryConstants.TITLE_TEXT.value
        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            BulkTransactionEntryConstants.TITLE_SIZE.value,
        )
        self.text_renderer.draw_text_over_image(
            title,
            self.base_x,
            self.start_y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BulkTransactionEntryConstants.TEXT_PRIMARY.value,
        )
        self.start_y += (
            BulkTransactionEntryConstants.TITLE_SIZE.value
            + BulkTransactionEntryConstants.TITLE_BOTTOM_MARGIN.value
        )

    def draw_column_headers(self):
        """Draw column header labels above the input grid."""
        header_h = BulkTransactionEntryConstants.HEADER_HEIGHT.value
        draw_rect(
            self.base_x,
            self.start_y,
            self.table_width,
            header_h,
            BulkTransactionEntryConstants.HEADER_BG.value,
        )
        current_x = self.base_x
        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            BulkTransactionEntryConstants.HEADER_TEXT_SIZE.value,
        )
        for key, value in self.headers.items():
            label = COLUMN_LABELS.get(key, "")
            if label:
                self.text_renderer.draw_text_over_image(
                    label,
                    current_x + 6,
                    self.start_y + 7,
                    ViewConstants.WINDOW_WIDTH.value,
                    ViewConstants.WINDOW_HEIGHT.value,
                    BulkTransactionEntryConstants.TEXT_PRIMARY.value,
                )
            current_x += value["width"] + BulkTransactionEntryConstants.COLUMN_PADDING.value

        self.start_y += header_h + BulkTransactionEntryConstants.ROW_SPACING.value

    def draw_remove_button(self, x, y, width, height):
        """Draw a single row's remove ('X') button."""
        font = self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            BulkTransactionEntryConstants.REMOVE_BTN_TEXT_SIZE.value,
        )
        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            width,
            height,
            BulkTransactionEntryConstants.REMOVE_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            font,
            0,
            0,
            BulkTransactionEntryConstants.REMOVE_BTN_TEXT_SIZE.value,
            2,
            BulkTransactionEntryConstants.REMOVE_BTN_TEXT_COLOR.value,
            BulkTransactionEntryConstants.REMOVE_BTN_SHADOW_COLOR.value,
        )
        self.remove_btn_bounds.append((x, y, width, height))

    def draw_table_rows(self):
        """Update row positions and draw all TextBox, Dropdown, and Remove controls."""
        row_h = BulkTransactionEntryConstants.ROW_HEIGHT.value
        row_spacing = BulkTransactionEntryConstants.ROW_SPACING.value
        self.remove_btn_bounds = []
        row_y = self.start_y

        # Position & draw base widgets row by row
        for row_idx in range(self.num_rows):
            current_x = self.base_x
            category_x = None

            for key, value in self.headers.items():
                if key == DBColumnNames.CATEGORY_PRIMARY.value:
                    category_x = current_x
                if key == "remove_btn":
                    self.draw_remove_button(current_x, row_y, value["width"], row_h)
                elif row_idx < len(value["data"]):
                    widget = value["data"][row_idx]
                    widget.x = current_x
                    widget.y = row_y
                    widget.draw()
                current_x += value["width"] + BulkTransactionEntryConstants.COLUMN_PADDING.value

            if self._is_custom_category(row_idx) and row_idx < len(self.custom_category_inputs):
                custom_box = self.custom_category_inputs[row_idx]
                custom_box.x = category_x
                custom_box.y = row_y + row_h + 6
                custom_box.draw()
                row_y += row_h + 6 + row_h + row_spacing
            else:
                row_y += row_h + row_spacing

        self.start_y = row_y

    def draw_open_dropdown_lists(self):
        """Draw expanded dropdown lists last so they render above buttons and rows."""
        for key, value in self.headers.items():
            if value["func"] == Dropdown:
                for widget in value["data"]:
                    widget.draw_list()

    def draw_action_buttons(self):
        """Draw Add Row, Save All, and Back buttons."""
        self.start_y += BulkTransactionEntryConstants.ADD_ROW_BTN_MARGIN_TOP.value
        btn_y = self.start_y

        # Add Row button
        add_x = self.base_x
        add_font = self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_SIZE.value,
        )
        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            add_x,
            btn_y,
            BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_HEIGHT.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            add_font,
            0,
            0,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_SIZE.value,
            3,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_COLOR.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_SHADOW_COLOR.value,
        )
        self.add_row_btn_bounds = (
            add_x,
            btn_y,
            BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_HEIGHT.value,
        )

        # Save All button
        save_x = (
            add_x
            + BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value
            + BulkTransactionEntryConstants.SAVE_BTN_MARGIN_LEFT.value
        )
        save_font = self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            BulkTransactionEntryConstants.SAVE_BTN_TEXT_SIZE.value,
        )
        save_label = "Save Changes" if self.is_edit_mode else BulkTransactionEntryConstants.SAVE_BTN_TEXT.value
        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            save_x,
            btn_y,
            BulkTransactionEntryConstants.SAVE_BTN_WIDTH.value,
            BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value,
            save_label,
            ViewConstants.WINDOW_WIDTH.value,
            save_font,
            0,
            0,
            BulkTransactionEntryConstants.SAVE_BTN_TEXT_SIZE.value,
            3,
            BulkTransactionEntryConstants.SAVE_BTN_TEXT_COLOR.value,
            BulkTransactionEntryConstants.SAVE_BTN_SHADOW_COLOR.value,
        )
        self.save_btn_bounds = (
            save_x,
            btn_y,
            BulkTransactionEntryConstants.SAVE_BTN_WIDTH.value,
            BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value,
        )

        # Back button
        back_x = (
            save_x
            + BulkTransactionEntryConstants.SAVE_BTN_WIDTH.value
            + BulkTransactionEntryConstants.BACK_BTN_MARGIN_LEFT.value
        )
        back_font = self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            BulkTransactionEntryConstants.BACK_BTN_TEXT_SIZE.value,
        )
        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            back_x,
            btn_y,
            BulkTransactionEntryConstants.BACK_BTN_WIDTH.value,
            BulkTransactionEntryConstants.BACK_BTN_HEIGHT.value,
            BulkTransactionEntryConstants.BACK_BTN_TEXT.value,
            ViewConstants.WINDOW_WIDTH.value,
            back_font,
            0,
            0,
            BulkTransactionEntryConstants.BACK_BTN_TEXT_SIZE.value,
            3,
            BulkTransactionEntryConstants.BACK_BTN_TEXT_COLOR.value,
            BulkTransactionEntryConstants.BACK_BTN_SHADOW_COLOR.value,
        )
        self.back_btn_bounds = (
            back_x,
            btn_y,
            BulkTransactionEntryConstants.BACK_BTN_WIDTH.value,
            BulkTransactionEntryConstants.BACK_BTN_HEIGHT.value,
        )

        self.start_y += BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value

    def draw_status(self):
        """Draw feedback message below buttons if present."""
        if not self.status_message:
            return
        self.start_y += BulkTransactionEntryConstants.STATUS_MARGIN_TOP.value
        color = (
            BulkTransactionEntryConstants.TEXT_ERROR.value
            if self.status_is_error
            else BulkTransactionEntryConstants.TEXT_SUCCESS.value
        )
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, 13)
        self.text_renderer.draw_text_over_image(
            self.status_message,
            self.base_x,
            self.start_y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            color,
        )
        self.start_y += 22

    def draw(self):
        """Draw the bulk transaction entry view."""
        # White card background matching other views
        draw_rect(
            ViewConstants.CARD_X.value,
            ViewConstants.CARD_Y.value,
            ViewConstants.CARD_WIDTH.value,
            max(ViewConstants.CARD_HEIGHT.value, self.get_content_height()),
            ViewConstants.CARD_BG.value,
        )

        self.start_y = ViewConstants.CARD_Y.value + BulkTransactionEntryConstants.START_Y.value
        self.draw_title()
        self.draw_column_headers()
        self.draw_table_rows()
        self.draw_action_buttons()
        self.draw_status()
        # Draw open dropdown menus last so they float above everything else
        self.draw_open_dropdown_lists()

    def handle_click(self, x: float, y: float):
        """Handle mouse clicks."""
        # First give open dropdowns priority so selecting an item isn't blocked by buttons below
        for key, value in self.headers.items():
            if value["func"] == Dropdown:
                for widget in value["data"]:
                    if widget.is_open:
                        widget.handle_click(x, y)
                        return None

        # Add Row button
        if self.add_row_btn_bounds:
            bx, by, bw, bh = self.add_row_btn_bounds
            if bx <= x <= bx + bw and by <= y <= by + bh:
                self.add_empty_row()
                self.status_message = ""
                return None

        # Save All button
        if self.save_btn_bounds:
            bx, by, bw, bh = self.save_btn_bounds
            if bx <= x <= bx + bw and by <= y <= by + bh:
                self.save_all_transactions()
                return None

        # Back button
        if self.back_btn_bounds:
            bx, by, bw, bh = self.back_btn_bounds
            if bx <= x <= bx + bw and by <= y <= by + bh:
                return "ADD_PLANNED_TRANSACTION"

        # Remove buttons
        for i, (bx, by, bw, bh) in enumerate(self.remove_btn_bounds):
            if bx <= x <= bx + bw and by <= y <= by + bh:
                self.remove_row(i)
                return None

        # TextBox and closed Dropdown clicks
        for key, value in self.headers.items():
            for widget in value["data"]:
                widget.handle_click(x, y)

        # Custom category write-in boxes (only active when 'Other' is selected)
        for row_idx, custom_box in enumerate(self.custom_category_inputs):
            if self._is_custom_category(row_idx):
                custom_box.handle_click(x, y)
            else:
                custom_box.is_focused = False

        return None

    def _insert_into_transactions(
        self,
        planned_id: int,
        merchant_name: str,
        amount: float,
        category_primary: str,
        dates: list,
    ) -> int:
        """Insert planned transaction occurrences into the general transactions DB."""
        db_path = MockDataSource().db_path
        inserted = 0
        conn = sqlite3.connect(str(db_path))
        try:
            cur = conn.cursor()
            for date_str in dates:
                txn_id = f"planned_{planned_id}_{date_str}"
                cur.execute(
                    """
                    INSERT OR IGNORE INTO transactions (
                        transaction_id, account_id, amount, iso_currency_code,
                        date, authorized_date, pending, merchant_name,
                        category_primary, payment_channel
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        txn_id,
                        "planned",
                        amount,
                        "USD",
                        date_str,
                        date_str,
                        1,
                        merchant_name,
                        category_primary,
                        "other",
                    ),
                )
                inserted += cur.rowcount
            conn.commit()
        finally:
            conn.close()
        return inserted

    def _delete_planned_from_transactions(self, planned_id: int) -> None:
        """Remove previously generated transaction rows for a planned transaction."""
        db_path = MockDataSource().db_path
        conn = sqlite3.connect(str(db_path))
        try:
            conn.execute(
                "DELETE FROM transactions WHERE transaction_id LIKE ?",
                (f"planned_{planned_id}_%",),
            )
            conn.commit()
        finally:
            conn.close()

    def save_all_transactions(self):
        """Validate and save rows to planned_transactions and sync into transactions."""
        saved_count = 0
        updated_count = 0
        tx_count = 0
        errors = []
        repo = self.repository

        for row_idx in range(self.num_rows):
            raw = {}
            for key, value in self.headers.items():
                if key != "remove_btn" and row_idx < len(value["data"]):
                    raw[key] = (value["data"][row_idx].get_value() or "").strip()

            # Skip rows where the user didn't enter any text fields
            if not any([
                raw.get(DBColumnNames.DATE.value),
                raw.get(DBColumnNames.MERCHANT_NAME.value),
                raw.get(DBColumnNames.AMOUNT.value),
                raw.get(DBColumnNames.END_DATE.value),
            ]):
                continue

            try:
                date_val = _parse_date(raw.get(DBColumnNames.DATE.value, ""))
                if not date_val:
                    raise ValueError("date is required")

                merchant_val = raw.get(DBColumnNames.MERCHANT_NAME.value, "")
                if not merchant_val:
                    raise ValueError("merchant is required")

                amt_str = raw.get(DBColumnNames.AMOUNT.value, "").replace("$", "").replace(",", "")
                if not amt_str:
                    raise ValueError("amount is required")
                amount_val = float(amt_str)

                category_val = raw.get(DBColumnNames.CATEGORY_PRIMARY.value) or "Other"
                if category_val.lower() == "other" and row_idx < len(self.custom_category_inputs):
                    custom_cat = (self.custom_category_inputs[row_idx].get_value() or "").strip()
                    if custom_cat:
                        category_val = custom_cat

                txn_type = (raw.get("txn_type") or "Income").strip()
                if txn_type == "Expenses":
                    amount_val = -abs(amount_val)
                elif txn_type == "Income":
                    amount_val = abs(amount_val)
                elif txn_type == "Transfers":
                    if "transfer" not in category_val.lower():
                        category_val = "TRANSFER_OUT" if amount_val < 0 else "TRANSFER_IN"

                recurrence_val = (raw.get(DBColumnNames.RECURRENCE.value) or "once").lower()
                end_date_raw = raw.get(DBColumnNames.END_DATE.value, "")
                end_date_val = _parse_date(end_date_raw) if end_date_raw else None

                # Validate recurrence dates before writing to either database
                occurrence_dates = _expand_recurrence_dates(date_val, recurrence_val, end_date_val)

                existing_id = self.editing_ids[row_idx] if row_idx < len(self.editing_ids) else None
                if existing_id is not None:
                    repo.update(
                        existing_id,
                        merchant_name=merchant_val,
                        amount=amount_val,
                        category_primary=category_val,
                        recurrence=recurrence_val,
                        date=date_val,
                        end_date=end_date_val,
                    )
                    self._delete_planned_from_transactions(existing_id)
                    tx_count += self._insert_into_transactions(
                        planned_id=existing_id,
                        merchant_name=merchant_val,
                        amount=amount_val,
                        category_primary=category_val,
                        dates=occurrence_dates,
                    )
                    updated_count += 1
                else:
                    planned_id = repo.create(
                        merchant_name=merchant_val,
                        amount=amount_val,
                        category_primary=category_val,
                        recurrence=recurrence_val,
                        date=date_val,
                        end_date=end_date_val,
                    )
                    tx_count += self._insert_into_transactions(
                        planned_id=planned_id,
                        merchant_name=merchant_val,
                        amount=amount_val,
                        category_primary=category_val,
                        dates=occurrence_dates,
                    )
                    saved_count += 1
            except Exception as exc:
                errors.append(f"Row {row_idx + 1}: {exc}")

        if errors:
            self.status_is_error = True
            self.status_message = f"Saved {saved_count + updated_count}. Error: {errors[0]}"
            return

        if saved_count == 0 and updated_count == 0:
            self.status_is_error = True
            self.status_message = "No rows to save. Enter Date, Merchant, and Amount."
            return

        self.status_is_error = False
        if self.is_edit_mode:
            self.status_message = (
                f"Updated {updated_count} planned"
                + (f", added {saved_count}" if saved_count else "")
                + f" ({tx_count} synced to transactions)."
            )
            return

        # Reset table back to 1 empty row after successful add
        for key, value in self.headers.items():
            value["data"].clear()
        self.custom_category_inputs.clear()
        self.editing_ids.clear()
        self.num_rows = 0
        self.add_empty_row()
        self.status_message = f"Saved {saved_count} planned ({tx_count} added to transactions)."

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement for dropdown hover highlights."""
        for key, value in self.headers.items():
            if value["func"] == Dropdown:
                for widget in value["data"]:
                    widget.handle_mouse_move(x, y)

    def handle_scroll(self, yoffset: float):
        """Scroll events handled by App."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Forward keyboard input to focused TextBox widgets."""
        for key_name, value in self.headers.items():
            if value["func"] == TextBox:
                for widget in value["data"]:
                    widget.handle_key(key, action, mods)
        for row_idx, custom_box in enumerate(self.custom_category_inputs):
            if self._is_custom_category(row_idx):
                custom_box.handle_key(key, action, mods)

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling."""
        row_h = BulkTransactionEntryConstants.ROW_HEIGHT.value
        row_step = row_h + BulkTransactionEntryConstants.ROW_SPACING.value
        extra_height = sum(
            row_h + 6 for row_idx in range(self.num_rows) if self._is_custom_category(row_idx)
        )
        return (
            BulkTransactionEntryConstants.START_Y.value
            + BulkTransactionEntryConstants.TITLE_SIZE.value
            + BulkTransactionEntryConstants.TITLE_BOTTOM_MARGIN.value
            + BulkTransactionEntryConstants.HEADER_HEIGHT.value
            + (self.num_rows * row_step)
            + extra_height
            + BulkTransactionEntryConstants.ADD_ROW_BTN_MARGIN_TOP.value
            + BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value
            + BulkTransactionEntryConstants.BOTTOM_PADDING.value
        )
