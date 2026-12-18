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
    ROW_HEIGHT = 30
    HEADER_HEIGHT = 40
    COLUMN_PADDING = 1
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
    PADDING = 10

    # Placeholder text
    PLACEHOLDER_DATE = "MM/DD/YYYY"
    PLACEHOLDER_MERCHANT = "Merchant name"
    PLACEHOLDER_AMOUNT = "0.00"
    PLACEHOLDER_END_DATE = "MM/DD/YYYY"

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

        self.categories = self.load_categories()

        self.recurrence_options = [r.value.title() for r in Recurrence]

        # Transaction rows data structure
        self.headers = self.get_headers()
        self.num_rows = 1
        self.add_empty_row()

        # Button bounds
        self.add_row_btn_bounds = None
        self.save_btn_bounds = None
        self.remove_btn_bounds = []

        # Cache placeholder text size
        self._cached_placeholder_text_size = None

    def load_categories(self):
        data_source = MockDataSource()
        categories = data_source.transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist()
        categories = [c.replace("_", " ").title() for c in categories]
        categories = sorted(categories)
        categories.append("Other")
        return categories 

    @property 
    def table_width(self):
        return (ViewConstants.CARD_WIDTH.value - self.base_x/2) * BulkTransactionEntryConstants.TABLE_WIDTH_PERCENT.value

    @property
    def repository(self):
        """Get planned transaction repository."""
        data_source = MockDataSource()
        return data_source.planned_transaction_repo

    def add_empty_row(self):
        """Add an empty transaction row."""
        self.num_rows += 1
        

    @property
    def placeholder_text_size(self):
        if self._cached_placeholder_text_size is None:
            sizes = []
            font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.TITLE_SIZE.value)
            for header, info in self.headers.items():
                if header not in ("remove_btn") and info["placeholder_text"] is not None:
                    placeholder_size = calculate_text_size_for_width(info["placeholder_text"], info["width"], font)
                    sizes.append(placeholder_size)
            self._cached_placeholder_text_size = min(sizes) - 2
        return self._cached_placeholder_text_size

    @property
    def column_widths(self):
        widths = {}
        for key, value in self.headers.items():
            widths[key] = value["width"]
        return widths

    def row(self):
        input_height = BulkTransactionEntryConstants.ROW_HEIGHT.value

        current_x = self.base_x
        self.headers = self.get_headers()

        for key, value in self.headers.items():
            y = self.start_y
            while len(self.headers[key]["data"]) < self.num_rows:
                if value["func"] == Dropdown:
                    artifact = value["func"](current_x, 0, value["width"], value["param"], 0, height=input_height, text_size=self.placeholder_text_size)

                elif value["func"] == TextBox:
                    artifact = value["func"](current_x, 0, value["width"], placeholder=value["placeholder_text"], height=input_height, text_size=self.placeholder_text_size)

                else:
                    break

                artifact.y = y 
                y = artifact.y + BulkTransactionEntryConstants.ROW_HEIGHT.value

                self.headers[key]["data"].append(artifact)

            current_x += BulkTransactionEntryConstants.COLUMN_PADDING.value + value["width"]
        
    def remove_row(self, index):
        """Remove a transaction row by index."""
        if self.num_rows > 1:
            for key, value in self.headers.items():
                if index < len(value["data"]):
                    value["data"].pop(index)
            self.num_rows -= 1
            self.remove_btn_bounds.pop(index)

    def draw_title(self):
        """Draw the title."""
        x = self.base_x
        y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.TITLE_SIZE.value)
        self.text_renderer.draw_text_over_image(
            BulkTransactionEntryConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BulkTransactionEntryConstants.TEXT_PRIMARY.value
        )

        self.start_y += BulkTransactionEntryConstants.TITLE_SIZE.value + BulkTransactionEntryConstants.TITLE_BOTTOM_MARGIN.value


    def get_headers(self):
        table_width = self.table_width
        return {DBColumnNames.DATE.value: {"width": table_width * BulkTransactionEntryConstants.COL_DATE_PERCENT.value,
                                           "func": TextBox,
                                           "param": None,
                                           "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_DATE.value,
                                           "data": []},
                DBColumnNames.MERCHANT_NAME.value: {"width": table_width * BulkTransactionEntryConstants.COL_MERCHANT_PERCENT.value,
                                                   "func": TextBox,
                                                   "param": None,
                                                   "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_MERCHANT.value,
                                                   "data": []},
                DBColumnNames.AMOUNT.value: {"width": table_width * BulkTransactionEntryConstants.COL_AMOUNT_PERCENT.value,
                                             "func": TextBox,
                                             "param": None,
                                             "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_AMOUNT.value,
                                             "data": []},
                DBColumnNames.CATEGORY_PRIMARY.value: {"width": table_width * BulkTransactionEntryConstants.COL_CATEGORY_PERCENT.value,
                                                       "func": Dropdown,
                                                       "param": self.categories,
                                                       "placeholder_text": None,
                                                       "data": []},
                DBColumnNames.RECURRENCE.value: {"width":table_width * BulkTransactionEntryConstants.COL_RECURRENCE_PERCENT.value,
                                                 "func": Dropdown,
                                                 "param": self.recurrence_options,
                                                 "placeholder_text": None,
                                                 "data": []},

                DBColumnNames.END_DATE.value: {"width":table_width * BulkTransactionEntryConstants.COL_END_DATE_PERCENT.value,
                                               "func": TextBox,
                                               "param": None,
                                               "placeholder_text": BulkTransactionEntryConstants.PLACEHOLDER_END_DATE.value,
                                               "data": []},
                "remove_btn": {"width": table_width * BulkTransactionEntryConstants.COL_REMOVE_PERCENT.value,
                               "func": self.draw_remove_button,
                               "param":None,
                               "placeholder_text": None,
                               "data": []}
        }
    
    def calculate_text_size(self, key, value):
        print(f"  Processing header: {key}")
        header_text = value["header"]
        width = value["width"]
        print(f"    Width: {width}")
        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.TITLE_SIZE.value)
        print(f"    Calling calculate_text_size_for_width...")
        header_text_size = calculate_text_size_for_width(header_text, width, font)
        print(f"    Calculated size: {header_text_size}")

        return header_text_size 

    def draw_remove_button(self, x , y):
        # Remove button

        remove_x = x + BulkTransactionEntryConstants.COLUMN_PADDING.value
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

        self.start_y += self.num_rows * BulkTransactionEntryConstants.ROW_HEIGHT.value

    def draw_table_rows(self):
        """Draw all transaction input rows."""
        self.headers = self.get_headers()

        base_x = self.base_x
        self.remove_btn_bounds = []
        row_height = BulkTransactionEntryConstants.ROW_HEIGHT.value

        table_width = self.table_width
        widths = self.column_widths

        # Create rows if needed
        self.row()

        # Draw all components
        for key, value in self.headers.items():
            if value["func"] in [TextBox, Dropdown]:
                for artifact in value["data"]:
                    artifact.draw()


        # Draw dropdown lists on top
        for key, value in self.headers.items():
            if value["func"] == Dropdown:
                for artifact in value["data"]:
                    artifact.draw_list()

        self.start_y += self.num_rows * BulkTransactionEntryConstants.ROW_HEIGHT.value

    def draw_action_buttons(self):
        self.draw_row_button()
        self.draw_save_button()

    def draw_row_button(self):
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

    def draw_save_button(self):
        # Save All button
        add_row_x = self.base_x
        save_x = add_row_x + BulkTransactionEntryConstants.ADD_ROW_BTN_WIDTH.value + BulkTransactionEntryConstants.SAVE_BTN_MARGIN_LEFT.value
        save_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BulkTransactionEntryConstants.SAVE_BTN_TEXT_SIZE.value)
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
        print("BulkTransactionEntry.draw() called")
        self.start_y = BulkTransactionEntryConstants.START_Y.value
        self.draw_title()
        print(f"After draw_title, start_y: {self.start_y}")
        self.draw_table_rows()
        print(f"After draw_table_rows, start_y: {self.start_y}")
        self.draw_action_buttons()
        print(f"After draw_action_buttons, start_y: {self.start_y}")

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
        print(f"handle_click called at ({x}, {y})")
        # Add Row button
        if self.add_row_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_row_btn_bounds
            print(f"Add row button bounds: ({btn_x}, {btn_y}, {btn_width}, {btn_height})")
            if (btn_x <= x <= btn_x + btn_width and btn_y <= y <= btn_y + btn_height):
                print("Add row button clicked!")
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
        for key, value in self.headers.items():
            for artifact in value["data"]:
                artifact.handle_click(x, y)

        return None

    def save_all_transactions(self):
        """Save all transaction rows to database."""
        self.headers = self.get_headers()
        for row_index in range(self.num_rows):
            values = {}
            for key, value in self.headers.items():
                if key != "remove_btn" and row_index < len(value["data"]):
                    artifact = value["data"][row_index]
                    val = artifact.get_value()
                    values[key] = val if val else None

            if values:
                self.repository.create(**values)

        # Clear all rows after successful save
        for key, value in self.headers.items():
            value["data"].clear()
        self.num_rows = 0
        self.add_empty_row()

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""

        for key, value in self.headers.items():
            if value["func"] == Dropdown:
                for artifact in value["data"]:
                    artifact.handle_mouse_move(x, y)


    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        for col_key, value in self.headers.items():
            if value["func"] == TextBox:
                for artifact in value["data"]:
                    artifact.handle_key(key, action)

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling."""
        return self.start_y + BulkTransactionEntryConstants.BOTTOM_PADDING.value
