from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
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
    ROW_PADDING = 15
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

    AMOUNT_COLUMN = "Total "
    DESCRIPTION_COLUMN = "description"
    NAME_COLUMN = "name"
    DATE_COLUMN = "Date Available "
    PLANNED_EXPENSES_AMOUNT = "amount"
    PLANNED_EXPENSES_DESCRIPTION = "What"
    PLANNED_EXPENSES_NAME = "Payee"
    PLANNED_EXPENSES_DATE = "date"

    START_Y =  TITLE_Y + 50 

class Expenses:
    """Expenses view showing actual and planned expenses."""

    def __init__(self, income=None, expenses=None, planned_expenses= None, background=None):
        """Initialize the expenses view.

        Args:
            income: Income data as DataFrame
            expenses: Expenses data as DataFrame
            background: The shared Background instance for text cutout effects
        """
        self.today = datetime.now()
        self.background = background
        self.text_renderer = TextRenderer()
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

    def draw_expense_row(self, expense: dict, row_index: int, y: float):
        """Draw a single expense row.

        Args:
            expense: Expense dictionary with date, description, amount
            row_index: Index of row for alternating colors
            y: Y position for the row
        """
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        padding = ExpensesConstants.ROW_PADDING.value

        # Row background (alternating colors)
        bg_color = ExpensesConstants.ROW_BG_EVEN.value if row_index % 2 == 0 else ExpensesConstants.ROW_BG_ODD.value
        draw_rect(
            x,
            y,
            ExpensesConstants.CONTENT_WIDTH.value,
            ExpensesConstants.ROW_HEIGHT.value,
            bg_color
        )

      
        # Bottom separator
        draw_rect(
            x,
            y + ExpensesConstants.ROW_HEIGHT.value,
            ExpensesConstants.CONTENT_WIDTH.value,
            ExpensesConstants.SEPARATOR_HEIGHT.value,
            ExpensesConstants.SEPARATOR_COLOR.value
        )

    def draw_data_rows(self, expenses_to_show):
        self.draw_row_backgrounds(len(expenses_to_show), self.start_y)
        self.draw_dates(expenses_to_show[ExpensesConstants.DATE_COLUMN.value], self.start_y)
        self.draw_descriptions(expenses_to_show[ExpensesConstants.DESCRIPTION_COLUMN.value], expenses_to_show[ExpensesConstants.NAME_COLUMN.value], self.start_y)
        self.draw_amounts(expenses_to_show[ExpensesConstants.AMOUNT_COLUMN.value], self.start_y)
        self.draw_separators(len(expenses_to_show), self.start_y)

    def draw_actual_expenses(self):
        """Draw actual expenses section."""
        section_y = ViewConstants.CARD_Y.value + ExpensesConstants.ACTUAL_SECTION_Y.value
        self.draw_section_header(ExpensesConstants.ACTUAL_SECTION_TEXT.value, section_y)
        filtered_expenses = self.filter_dataframe_by_na(self.expenses, ExpensesConstants.AMOUNT_COLUMN.value)
        filtered_expenses = self.filter_df_by_zero(filtered_expenses, ExpensesConstants.AMOUNT_COLUMN.value)
        filtered_expenses = self.filter_df_by_date(filtered_expenses, ExpensesConstants.DATE_COLUMN.value)
        expenses_to_show = filtered_expenses.head(ExpensesConstants.MAX_ACTUAL_ROWS.value)

        self.draw_data_rows(expenses_to_show)

        # Update start_y for next section
        self.start_y += (len(expenses_to_show) * ExpensesConstants.ROW_HEIGHT.value) + ExpensesConstants.SECTION_SPACING.value

    def filter_dataframe_by_date(self, df, column):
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

        filtered_expenses = self.filter_dataframe_by_na(self.planned_expenses, ExpensesConstants.PLANNED_EXPENSES_AMOUNT.value)
        expenses_to_show = filtered_expenses.head(ExpensesConstants.MAX_PLANNED_ROWS.value)

        self.draw_data_rows(expenses_to_show)

        # Update start_y for next section (if needed)
        self.start_y += (len(expenses_to_show) * ExpensesConstants.ROW_HEIGHT.value) + ExpensesConstants.SECTION_SPACING.value

    def draw_back_button(self):
        """Draw the back button."""
        
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            ExpensesConstants.BACK_BTN_WIDTH.value,
            ExpensesConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the expenses view."""
        self.start_y = ExpensesConstants.START_Y.value
        self.draw_back_button()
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

    def get_row_y(self, idx):
        """Calculate Y position for a row index."""
        return self.start_y + (idx * ExpensesConstants.ROW_HEIGHT.value)

    def draw_row_backgrounds(self, num_rows, start_y):
        """Draw all row backgrounds."""
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        for idx in range(num_rows):
            row_y = self.get_row_y(idx)
            bg_color = ExpensesConstants.ROW_BG_EVEN.value if idx % 2 == 0 else ExpensesConstants.ROW_BG_ODD.value
            draw_rect(x, row_y, ExpensesConstants.CONTENT_WIDTH.value, ExpensesConstants.ROW_HEIGHT.value, bg_color)

    def draw_dates(self, date_column, start_y):
        """Draw all dates from the date column."""
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        padding = ExpensesConstants.ROW_PADDING.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, ExpensesConstants.DATE_SIZE.value)

        for idx, date_val in enumerate(date_column):
            row_y = self.get_row_y(idx)
            date_str = date_val.strftime('%Y-%m-%d') if hasattr(date_val, 'strftime') else ('N/A' if pd.isna(date_val) else str(date_val))
            self.text_renderer.draw_text_over_image(date_str, x + padding, row_y + padding, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, ExpensesConstants.TEXT_SECONDARY.value)

    def draw_descriptions(self, description_column, name_column, start_y):
        """Draw all descriptions from the description/name columns."""
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        padding = ExpensesConstants.ROW_PADDING.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, ExpensesConstants.CELL_SIZE.value)

        for idx, (desc, name) in enumerate(zip(description_column, name_column)):
            row_y = self.get_row_y(idx)
            description = desc if pd.notna(desc) else (name if pd.notna(name) else 'N/A')
            self.text_renderer.draw_text_over_image(str(description)[:40], x + ExpensesConstants.DATE_COLUMN_WIDTH.value + padding, row_y + padding, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, ExpensesConstants.TEXT_PRIMARY.value)

    def draw_amounts(self, amount_column, start_y):
        """Draw all amounts from the amount column."""
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        padding = ExpensesConstants.ROW_PADDING.value

        for idx, amount_val in enumerate(amount_column):
            row_y = self.get_row_y(idx)
            amount = amount_val if pd.notna(amount_val) else 0
            amount_str = f"${amount:,.2f}"
            self.text_renderer.draw_text_over_image(amount_str, x + ExpensesConstants.DATE_COLUMN_WIDTH.value + ExpensesConstants.DESCRIPTION_COLUMN_WIDTH.value + padding, row_y + padding, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, ExpensesConstants.TEXT_EXPENSE.value)

    def draw_separators(self, num_rows, start_y):
        """Draw all bottom separators."""
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
        for idx in range(num_rows):
            row_y = self.get_row_y(idx)
            draw_rect(x, row_y + ExpensesConstants.ROW_HEIGHT.value, ExpensesConstants.CONTENT_WIDTH.value, ExpensesConstants.SEPARATOR_HEIGHT.value, ExpensesConstants.SEPARATOR_COLOR.value)