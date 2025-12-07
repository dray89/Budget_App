from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_button_cutout, calculate_text_width, calculate_text_size_for_width
from view_constants import ViewConstants
from textbox import TextBox
from dropdown import Dropdown
from mock_data_source import MockDataSource
from column_names import DBColumnNames
from planned_transaction_repository import Recurrence
from datetime import datetime
import pandas as pd


class BulkTransactionEntryConstants(Enum):
    """Bulk transaction entry screen configuration constants."""

    # Layout
    START_X_OFFSET = 60
    START_Y = 40

    # Title
    TITLE_TEXT = "Bulk Add Transactions"
    TITLE_SIZE = 32
    TITLE_BOTTOM_MARGIN = 30

    # Table
    TABLE_START_Y_OFFSET = 20
    ROW_HEIGHT = 35
    HEADER_HEIGHT = 40
    COLUMN_PADDING = 1
    INPUT_HEIGHT = 30
    TABLE_WIDTH_PERCENT = 1.0

    # Column width percentages (must add up to 1.0)
    COL_DATE_PERCENT = 0.12
    COL_MERCHANT_PERCENT = 0.25
    COL_AMOUNT_PERCENT = 0.12
    COL_CATEGORY_PERCENT = 0.20
    COL_RECURRENCE_PERCENT = 0.15
    COL_END_DATE_PERCENT = 0.12
    COL_REMOVE_PERCENT = 0.04

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    HEADER_BG = (241, 245, 249, 255)
    ROW_BG = (255, 255, 255, 255)
    ROW_ALT_BG = (249, 250, 251, 255)
    BORDER_COLOR = (226, 232, 240, 255)

    # Buttons
    ADD_ROW_BTN_WIDTH = 120
    ADD_ROW_BTN_HEIGHT = 40
    ADD_ROW_BTN_TEXT = "Add Row"
    ADD_ROW_BTN_TEXT_SIZE = 14
    ADD_ROW_BTN_TEXT_COLOR = (255, 255, 255, 255)
    ADD_ROW_BTN_SHADOW_COLOR = (34, 197, 94, 255)
    ADD_ROW_BTN_MARGIN_TOP = 20

    SAVE_BTN_WIDTH = 120
    SAVE_BTN_HEIGHT = 40
    SAVE_BTN_TEXT = "Save All"
    SAVE_BTN_TEXT_SIZE = 14
    SAVE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    SAVE_BTN_SHADOW_COLOR = (49, 126, 241, 255)
    SAVE_BTN_MARGIN_LEFT = 15

    REMOVE_BTN_WIDTH = 30
    REMOVE_BTN_HEIGHT = 30
    REMOVE_BTN_TEXT = "X"
    REMOVE_BTN_TEXT_SIZE = 14
    REMOVE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    REMOVE_BTN_SHADOW_COLOR = (220, 38, 38, 255)

    BOTTOM_PADDING = 50
    PADDING = 5

class BulkTransactionEntry:
    """Spreadsheet-style bulk transaction entry view."""

    def __init__(self, background=None):
        """Initialize the bulk transaction entry view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        self.background = background
        self.base_x = ViewConstants.CARD_X.value + BulkTransactionEntryConstants.START_X_OFFSET.value
        self.text_renderer = TextRenderer()
        self.start_y = BulkTransactionEntryConstants.START_Y.value

        # Load categories and recurrence options
        data_source = MockDataSource()
        categories = data_source.transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist()
        categories = [c.replace("_", " ").title() for c in categories]
        categories = sorted(categories)
        categories.append("Other")
        self.categories = categories

        self.recurrence_options = [r.value.title() for r in Recurrence]

        # Transaction rows data structure
        self.transaction_rows = []
        self.add_empty_row()
        
        # Button bounds
        self.add_row_btn_bounds = None
        self.save_btn_bounds = None
        self.remove_btn_bounds = []

    @property 
    def table_width(self):
        return (ViewConstants.CARD_WIDTH.value - self.base_x) * BulkTransactionEntryConstants.TABLE_WIDTH_PERCENT.value

    @property
    def repository(self):
        """Get planned transaction repository."""
        data_source = MockDataSource()
        return data_source.planned_transaction_repo

    def add_empty_row(self):
        """Add an empty transaction row."""

        input_height = BulkTransactionEntryConstants.INPUT_HEIGHT.value
        base_x = self.base_x
        table_width = self.table_width
        date_width = table_width * BulkTransactionEntryConstants.COL_DATE_PERCENT.value
        merchant_width = table_width * BulkTransactionEntryConstants.COL_MERCHANT_PERCENT.value
        amount_width = table_width * BulkTransactionEntryConstants.COL_AMOUNT_PERCENT.value
        category_width = table_width * BulkTransactionEntryConstants.COL_CATEGORY_PERCENT.value
        recurrence_width = table_width * BulkTransactionEntryConstants.COL_RECURRENCE_PERCENT.value
        end_date_width = table_width * BulkTransactionEntryConstants.COL_END_DATE_PERCENT.value

        font_type = ViewConstants.FONT_TYPE.value
        padding = BulkTransactionEntryConstants.PADDING.value
        date_text_size = calculate_text_size_for_width("YYYY-MM-DD", date_width - padding, font_type)
        merchant_text_size = calculate_text_size_for_width("Merchant Name", merchant_width - padding, font_type)
        amount_text_size = calculate_text_size_for_width("0000.00", amount_width - padding, font_type)
        end_date_text_size = calculate_text_size_for_width("End Date", end_date_width - padding, font_type)
        text_size = min([date_text_size, merchant_text_size, amount_text_size, end_date_text_size])

        row_data = {
            'date_textbox': TextBox(base_x, 0, date_width, placeholder="YYYY-MM-DD", height=input_height, text_size=text_size),
            'merchant_textbox': TextBox(base_x, 0, merchant_width, placeholder="Merchant", height=input_height, text_size=text_size),
            'amount_textbox': TextBox(base_x, 0, amount_width, placeholder="0.00", height=input_height, text_size=text_size),
            'category_dropdown': Dropdown(base_x, 0, category_width, self.categories, 0, height=input_height, text_size = text_size),
            'recurrence_dropdown': Dropdown(base_x, 0, recurrence_width, self.recurrence_options, 0, height=input_height, text_size = text_size),
            'end_date_textbox': TextBox(base_x, 0, end_date_width, placeholder="End Date", height=input_height, text_size= text_size)
        }

        self.transaction_rows.append(row_data)

    def remove_row(self, index):
        """Remove a transaction row by index."""
        if len(self.transaction_rows) > 1:
            self.transaction_rows.pop(index)
            self.remove_btn_bounds.pop(index)

    def draw_title(self):
        """Draw the title."""
        x = self.base_x
        y = self.start_y

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.TITLE_SIZE.value)
        self.text_renderer.draw_text_over_image(
            BulkTransactionEntryConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BulkTransactionEntryConstants.TEXT_PRIMARY.value
        )

        self.start_y += BulkTransactionEntryConstants.TITLE_SIZE.value + BulkTransactionEntryConstants.TITLE_BOTTOM_MARGIN.value

    def draw_table_header(self):
        """Draw the table header row."""
        base_x = self.base_x
        y = self.start_y

        table_width = self.table_width

        headers = [
            ("Date", table_width * BulkTransactionEntryConstants.COL_DATE_PERCENT.value),
            ("Merchant", table_width * BulkTransactionEntryConstants.COL_MERCHANT_PERCENT.value),
            ("Amount", table_width * BulkTransactionEntryConstants.COL_AMOUNT_PERCENT.value),
            ("Category", table_width * BulkTransactionEntryConstants.COL_CATEGORY_PERCENT.value),
            ("Recurrence", table_width * BulkTransactionEntryConstants.COL_RECURRENCE_PERCENT.value),
            ("End Date", table_width * BulkTransactionEntryConstants.COL_END_DATE_PERCENT.value),
            ("", table_width * BulkTransactionEntryConstants.COL_REMOVE_PERCENT.value)
        ]

        current_x = base_x
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, 14)

        for header_text, width in headers:
            self.text_renderer.draw_text_over_image(
                header_text,
                current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value,
                y + 10,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                BulkTransactionEntryConstants.TEXT_PRIMARY.value
            )
            current_x += width

        self.start_y += BulkTransactionEntryConstants.HEADER_HEIGHT.value

    def draw_table_rows(self):
        """Draw all transaction input rows."""
        base_x = self.base_x
        self.remove_btn_bounds = []
        row_height = BulkTransactionEntryConstants.ROW_HEIGHT.value

        table_width = self.table_width
        date_width = table_width * BulkTransactionEntryConstants.COL_DATE_PERCENT.value
        merchant_width = table_width * BulkTransactionEntryConstants.COL_MERCHANT_PERCENT.value
        amount_width = table_width * BulkTransactionEntryConstants.COL_AMOUNT_PERCENT.value
        category_width = table_width * BulkTransactionEntryConstants.COL_CATEGORY_PERCENT.value
        recurrence_width = table_width * BulkTransactionEntryConstants.COL_RECURRENCE_PERCENT.value
        end_date_width = table_width * BulkTransactionEntryConstants.COL_END_DATE_PERCENT.value

        for i, row in enumerate(self.transaction_rows):
            y = self.start_y + (i * row_height)
            current_x = base_x

            # Date
            row['date_textbox'].x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            row['date_textbox'].y = y + 5
            row['date_textbox'].draw()
            current_x += date_width

            # Merchant
            row['merchant_textbox'].x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            row['merchant_textbox'].y = y + 5
            row['merchant_textbox'].draw()
            current_x += merchant_width

            # Amount
            row['amount_textbox'].x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            row['amount_textbox'].y = y + 5
            row['amount_textbox'].draw()
            current_x += amount_width

            # Category dropdown
            row['category_dropdown'].x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            row['category_dropdown'].y = y + 5
            row['category_dropdown'].draw()
            current_x += category_width

            # Recurrence dropdown
            row['recurrence_dropdown'].x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            row['recurrence_dropdown'].y = y + 5
            row['recurrence_dropdown'].draw()
            current_x += recurrence_width

            # End Date
            row['end_date_textbox'].x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            row['end_date_textbox'].y = y + 5
            row['end_date_textbox'].draw()
            current_x += end_date_width

            # Remove button
            remove_x = current_x + BulkTransactionEntryConstants.COLUMN_PADDING.value
            remove_y = y + 7

            font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.REMOVE_BTN_TEXT_SIZE.value)
            text_width = calculate_text_width(BulkTransactionEntryConstants.REMOVE_BTN_TEXT.value, BulkTransactionEntryConstants.REMOVE_BTN_TEXT_SIZE.value, font)
            text_x = BulkTransactionEntryConstants.REMOVE_BTN_WIDTH.value / 2 - text_width / 2

            draw_button_cutout(
                self.text_renderer,
                self.background.texture_id,
                remove_x,
                remove_y,
                BulkTransactionEntryConstants.REMOVE_BTN_WIDTH.value,
                BulkTransactionEntryConstants.REMOVE_BTN_HEIGHT.value,
                BulkTransactionEntryConstants.REMOVE_BTN_TEXT.value,
                text_width,
                font,
                text_x,
                (BulkTransactionEntryConstants.REMOVE_BTN_HEIGHT.value - BulkTransactionEntryConstants.REMOVE_BTN_TEXT_SIZE.value) // 2,
                BulkTransactionEntryConstants.REMOVE_BTN_TEXT_SIZE.value,
                1,
                BulkTransactionEntryConstants.REMOVE_BTN_TEXT_COLOR.value,
                BulkTransactionEntryConstants.REMOVE_BTN_SHADOW_COLOR.value
            )

            self.remove_btn_bounds.append((remove_x, remove_y, BulkTransactionEntryConstants.REMOVE_BTN_WIDTH.value, BulkTransactionEntryConstants.REMOVE_BTN_HEIGHT.value))

        self.start_y += len(self.transaction_rows) * BulkTransactionEntryConstants.ROW_HEIGHT.value

        # Draw dropdown lists on top
        for row in self.transaction_rows:
            row['category_dropdown'].draw_list()
            row['recurrence_dropdown'].draw_list()

    def draw_action_buttons(self):
        """Draw Add Row and Save All buttons."""
        self.start_y += BulkTransactionEntryConstants.ADD_ROW_BTN_MARGIN_TOP.value
        base_x = self.base_x

        # Add Row button
        add_row_x = base_x
        add_row_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT.value, BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_SIZE.value, font)
        text_x = BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            add_row_x,
            add_row_y,
            BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_HEIGHT.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (BulkTransactionEntryConstants.ADD_ROW_BTN_HEIGHT.value - BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_SIZE.value) // 2,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_SIZE.value,
            1,
            BulkTransactionEntryConstants.ADD_ROW_BTN_TEXT_COLOR.value,
            BulkTransactionEntryConstants.ADD_ROW_BTN_SHADOW_COLOR.value
        )

        self.add_row_btn_bounds = (add_row_x, add_row_y, BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value, BulkTransactionEntryConstants.ADD_ROW_BTN_HEIGHT.value)

        # Save All button
        save_x = add_row_x + BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value + BulkTransactionEntryConstants.SAVE_BTN_MARGIN_LEFT.value
        save_y = self.start_y

        text_width = calculate_text_width(BulkTransactionEntryConstants.SAVE_BTN_TEXT.value, BulkTransactionEntryConstants.SAVE_BTN_TEXT_SIZE.value, font)
        text_x = BulkTransactionEntryConstants.SAVE_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            save_x,
            save_y,
            BulkTransactionEntryConstants.SAVE_BTN_WIDTH.value,
            BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value,
            BulkTransactionEntryConstants.SAVE_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value - BulkTransactionEntryConstants.SAVE_BTN_TEXT_SIZE.value) // 2,
            BulkTransactionEntryConstants.SAVE_BTN_TEXT_SIZE.value,
            1,
            BulkTransactionEntryConstants.SAVE_BTN_TEXT_COLOR.value,
            BulkTransactionEntryConstants.SAVE_BTN_SHADOW_COLOR.value
        )

        self.save_btn_bounds = (save_x, save_y, BulkTransactionEntryConstants.SAVE_BTN_WIDTH.value, BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value)

        self.start_y += BulkTransactionEntryConstants.SAVE_BTN_HEIGHT.value

    def draw(self):
        """Draw the bulk transaction entry view."""
        self.start_y = BulkTransactionEntryConstants.START_Y.value
        self.draw_title()
        self.draw_table_header()
        self.draw_table_rows()
        self.draw_action_buttons()

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
        # Add Row button
        if self.add_row_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_row_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and btn_y <= y <= btn_y + btn_height):
                self.add_empty_row()
                return None

        # Save All button
        if self.save_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.save_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and btn_y <= y <= btn_y + btn_height):
                self.save_all_transactions()
                return None

        # Remove buttons
        for i, (btn_x, btn_y, btn_width, btn_height) in enumerate(self.remove_btn_bounds):
            if (btn_x <= x <= btn_x + btn_width and btn_y <= y <= btn_y + btn_height):
                self.remove_row(i)
                return None

        # Handle textbox and dropdown clicks
        for row in self.transaction_rows:
            row['date_textbox'].handle_click(x, y)
            row['merchant_textbox'].handle_click(x, y)
            row['amount_textbox'].handle_click(x, y)
            row['category_dropdown'].handle_click(x, y)
            row['recurrence_dropdown'].handle_click(x, y)
            row['end_date_textbox'].handle_click(x, y)

        return None

    def save_all_transactions(self):
        """Save all transaction rows to database."""
        # Custom logging logic: Saving bulk transactions

        for row in self.transaction_rows:
            date = row['date_textbox'].get_value()
            merchant = row['merchant_textbox'].get_value()
            amount_str = row['amount_textbox'].get_value()
            category = row['category_dropdown'].get_selected_value()
            recurrence = row['recurrence_dropdown'].get_selected_value().lower()
            end_date = row['end_date_textbox'].get_value()

            # Skip empty rows
            if not merchant or not amount_str or not date:
                continue

            try:
                amount = float(amount_str)

                self.repository.create(
                    merchant_name=merchant,
                    amount=amount,
                    category_primary=category,
                    recurrence=recurrence,
                    date=date,
                    end_date=end_date if end_date else None
                )
            except ValueError:
                # Custom logging logic: Invalid amount format
                continue
            except Exception as e:
                # Custom logging logic: Error saving transaction
                continue

        # Clear all rows after successful save
        self.transaction_rows.clear()
        self.add_empty_row()

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        for row in self.transaction_rows:
            row['category_dropdown'].handle_mouse_move(x, y)
            row['recurrence_dropdown'].handle_mouse_move(x, y)

    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        for row in self.transaction_rows:
            row['date_textbox'].handle_key(key, action)
            row['merchant_textbox'].handle_key(key, action)
            row['amount_textbox'].handle_key(key, action)
            row['end_date_textbox'].handle_key(key, action)

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling."""
        return self.start_y + BulkTransactionEntryConstants.BOTTOM_PADDING.value
