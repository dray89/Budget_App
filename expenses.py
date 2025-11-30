from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
from data_table_view import DataTableView
from column_names import ColumnNames
import gl_wrapper as gl
import numpy as np
import pandas as pd
from helpers import draw_texture
from datetime import datetime

class ExpensesConstants(Enum):
    """Expenses screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_Y = 40
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Expenses"

    # Section headers
    SECTION_HEADER_SIZE = 18
    ACTUAL_SECTION_Y = 100
    PLANNED_SECTION_Y = 380
    ACTUAL_SECTION_TEXT = "Actual Expenses"
    PLANNED_SECTION_TEXT = "Planned Expenses"

    # Transaction list
    LIST_START_OFFSET = 40
    ROW_HEIGHT = 60
    ROW_PADDING_X = 15
    ROW_PADDING_Y = 15
    SEPARATOR_HEIGHT = 1
    SECTION_SPACING = 60  # Space between sections

    # Column widths
    DATE_COLUMN_WIDTH = 120
    DESCRIPTION_COLUMN_WIDTH = 320
    AMOUNT_COLUMN_WIDTH = 150

    # Text sizes
    HEADER_SIZE = 14
    CELL_SIZE = 13
    DATE_SIZE = 12

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    TEXT_EXPENSE = (220, 53, 69, 255)  # Red for expenses
    ROW_BG_EVEN = (0.98, 0.98, 0.98, 1)
    ROW_BG_ODD = (1, 1, 1, 1)
    SEPARATOR_COLOR = (0.9, 0.9, 0.9, 1)
    HEADER_BG = (0.95, 0.95, 0.95, 1)
    SECTION_HEADER_COLOR = (21, 101, 192, 255)  # Blue accent

    # Back button
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 20
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "Welcome"

    # Display limits
    MAX_ACTUAL_ROWS = 5
    MAX_PLANNED_ROWS = 3

    START_Y =  TITLE_Y + 50 

class Expenses(DataTableView):
    """Expenses view showing actual and planned expenses."""

    def __init__(self, income=None, expenses=None, planned_expenses= None, background=None):
        """Initialize the expenses view.

        Args:
            income: Income data as DataFrame
            expenses: Expenses data as DataFrame
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()
        self.income = income if income is not None else pd.DataFrame()
        self.expenses = expenses if expenses is not None else pd.DataFrame()
        self.planned_expenses = planned_expenses
        self.start_y = ExpensesConstants.START_Y.value

        # Load back button
        self.back_btn_texture = gl.load_texture(
            resource_path(ExpensesConstants.BACK_BTN_ICON.value),
            transpose=True
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + ExpensesConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = ExpensesConstants.BACK_BTN_Y_OFFSET.value

    def get_data(self):
        """Get current expenses data."""
        return self.expenses

    def draw_title(self):
        """Draw the expenses title."""
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + ExpensesConstants.TITLE_Y.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            ExpensesConstants.TITLE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            ExpensesConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            ExpensesConstants.TEXT_PRIMARY.value
        )

    def draw_section_header(self, text: str, y: float):
        """Draw a section header.

        Args:
            text: Header text
            y: Y position
        """
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            ExpensesConstants.SECTION_HEADER_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            ExpensesConstants.SECTION_HEADER_COLOR.value
        )

    def draw_expense_rows(self, expenses_to_show, date_col, desc_col, name_col, amount_col):
        """Draw expense rows using base class draw_data_rows."""
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        pad_x = ExpensesConstants.ROW_PADDING_X.value
        pad_y = ExpensesConstants.ROW_PADDING_Y.value

        date_x = x + pad_x
        desc_x = x + ExpensesConstants.DATE_COLUMN_WIDTH.value + pad_x
        amount_x = x + ExpensesConstants.DATE_COLUMN_WIDTH.value + ExpensesConstants.DESCRIPTION_COLUMN_WIDTH.value + pad_x

        self.draw_data_rows(
            expenses_to_show,
            date_col,
            desc_col,
            name_col,
            amount_col,
            x,
            ExpensesConstants.CONTENT_WIDTH.value,
            ExpensesConstants.ROW_HEIGHT.value,
            ExpensesConstants.ROW_BG_EVEN.value,
            ExpensesConstants.ROW_BG_ODD.value,
            date_x,
            ExpensesConstants.DATE_SIZE.value,
            ExpensesConstants.TEXT_SECONDARY.value,
            desc_x,
            ExpensesConstants.CELL_SIZE.value,
            ExpensesConstants.TEXT_PRIMARY.value,
            amount_x,
            ExpensesConstants.TEXT_EXPENSE.value,
            ExpensesConstants.SEPARATOR_HEIGHT.value,
            ExpensesConstants.SEPARATOR_COLOR.value
        )

    def draw_actual_expenses(self):
        """Draw actual expenses section."""
        section_y = ViewConstants.CARD_Y.value + ExpensesConstants.ACTUAL_SECTION_Y.value
        self.draw_section_header(ExpensesConstants.ACTUAL_SECTION_TEXT.value, section_y)

        filtered_expenses = self.filter_dataframe_by_na(self.expenses, ColumnNames.EXPENSE_AMOUNT.value)
        filtered_expenses = self.filter_df_by_zero(filtered_expenses, ColumnNames.EXPENSE_AMOUNT.value)
        filtered_expenses = self.filter_df_by_date(filtered_expenses, ColumnNames.EXPENSE_DATE.value)
        expenses_to_show = filtered_expenses.tail(ExpensesConstants.MAX_ACTUAL_ROWS.value)

        if not expenses_to_show.empty:
            self.draw_expense_rows(expenses_to_show, ColumnNames.EXPENSE_DATE.value, ColumnNames.EXPENSE_DESCRIPTION.value, ColumnNames.EXPENSE_NAME.value, ColumnNames.EXPENSE_AMOUNT.value)

        # Update start_y for next section
        self.start_y += (len(expenses_to_show) * ExpensesConstants.ROW_HEIGHT.value) + ExpensesConstants.SECTION_SPACING.value

    def filter_df_by_date(self, df, column):
        return df[df[column] <= self.today]

    def filter_dataframe_by_na(self, df, column):
        return df[df[column].notnull()]

    def filter_df_by_zero(self, df, column):
        return df[df[column] != 0]

    def draw_planned_expenses(self):
        """Draw planned expenses section."""
        section_y = self.start_y - ExpensesConstants.LIST_START_OFFSET.value
        self.draw_section_header(ExpensesConstants.PLANNED_SECTION_TEXT.value, section_y)

        if self.planned_expenses.empty:
            return

        filtered_expenses = self.filter_dataframe_by_na(self.planned_expenses, ColumnNames.PLANNED_EXPENSE_AMOUNT.value)
        expenses_to_show = filtered_expenses.head(ExpensesConstants.MAX_PLANNED_ROWS.value)

        if not expenses_to_show.empty:
            self.draw_expense_rows(expenses_to_show, ColumnNames.PLANNED_EXPENSE_DATE.value, ColumnNames.PLANNED_EXPENSE_DESCRIPTION.value, ColumnNames.PLANNED_EXPENSE_NAME.value, ColumnNames.PLANNED_EXPENSE_AMOUNT.value)

        # Update start_y for next section (if needed)
        self.start_y += (len(expenses_to_show) * ExpensesConstants.ROW_HEIGHT.value) + ExpensesConstants.SECTION_SPACING.value


    def draw(self):
        """Draw the expenses view."""
        self.start_y = ExpensesConstants.START_Y.value
        self.draw_title()
        self.draw_actual_expenses()
        self.draw_planned_expenses()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of expenses content
        """
        actual_count = min(len(self.expenses), ExpensesConstants.MAX_ACTUAL_ROWS.value)
        planned_count = min(len(self.planned_expenses), ExpensesConstants.MAX_PLANNED_ROWS.value)

        return (
            ExpensesConstants.PLANNED_SECTION_Y.value +
            ExpensesConstants.LIST_START_OFFSET.value +
            (planned_count * ExpensesConstants.ROW_HEIGHT.value) +
            50  # Bottom padding
        )

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        # Check back button click
        if (self.back_btn_x <= x <= self.back_btn_x + ExpensesConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + ExpensesConstants.BACK_BTN_HEIGHT.value):
            return ExpensesConstants.BACK_BTN_DEST.value
        return None

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        pass

    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        pass

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        pass

