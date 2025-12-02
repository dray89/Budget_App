from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path, draw_button_cutout, calculate_text_width, draw_texture
from view_constants import ViewConstants
from data_table_view import DataTableView
from column_names import ColumnNames, DBColumnNames
from mock_data_source import MockDataSource
import gl_wrapper as gl
import numpy as np
import pandas as pd
from datetime import datetime

class ExpensesConstants(Enum):
    """Expenses screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Category filtering
    CATEGORY_FILTER = "%TRANSFER%"

    # Title
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Expenses"
    TITLE_BOTTOM_MARGIN = 30 

    # Section headers
    SECTION_HEADER_SIZE = 18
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

    # Display limits
    INITIAL_ACTUAL_ROWS = 5
    INITIAL_PLANNED_ROWS = 3
    ROWS_PER_LOAD = 5

    # Load More button
    LOAD_MORE_BTN_HEIGHT = 40
    LOAD_MORE_BTN_WIDTH = 100
    LOAD_MORE_BTN_MARGIN_TOP = 20
    LOAD_MORE_BTN_MARGIN_BOTTOM = 20
    LOAD_MORE_BTN_TEXT = "Load More"
    LOAD_MORE_BTN_TEXT_SIZE = 14
    LOAD_MORE_BTN_TEXT_OFFSET_X = 32
    LOAD_MORE_BTN_TEXT_OFFSET_Y = 13
    LOAD_MORE_BTN_TEXT_THICKNESS = 2
    LOAD_MORE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    LOAD_MORE_BTN_SHADOW_COLOR = (80, 80, 80, 255)

    # Action buttons
    ACTION_BTN_HEIGHT = 40
    ACTION_BTN_WIDTH = 150
    ACTION_BTN_SPACING = 20
    ACTION_BTN_MARGIN_TOP = 40
    EDIT_CATEGORIES_BTN_TEXT = "Edit Categories"
    ADD_PLANNED_BTN_TEXT = "Add Planned Expense"
    ACTION_BTN_TEXT_SIZE = 14
    ACTION_BTN_TEXT_OFFSET_Y = 13
    ACTION_BTN_TEXT_THICKNESS = 2
    ACTION_BTN_TEXT_COLOR = (255, 255, 255, 255)
    ACTION_BTN_SHADOW_COLOR = (80, 80, 80, 255)

    BOTTOM_PADDING = 50
    START_Y = 40

class Expenses(DataTableView):
    """Expenses view showing actual and planned expenses."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the expenses view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()

        # Load expense data from data source
        data_source = MockDataSource()
        self.expenses = data_source.expenses
        self.planned_expenses = data_source.planned_expenses

        self.start_y = ExpensesConstants.START_Y.value

        # Track how many rows to display
        self.actual_rows_to_show = ExpensesConstants.INITIAL_ACTUAL_ROWS.value
        self.planned_rows_to_show = ExpensesConstants.INITIAL_PLANNED_ROWS.value

        # Track button positions for click handling
        self.actual_load_more_btn_bounds = None
        self.planned_load_more_btn_bounds = None
        self.edit_categories_btn_bounds = None
        self.add_planned_btn_bounds = None

    def get_data(self):
        """Get current expenses data."""
        return self.expenses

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
            ExpensesConstants.TEXT_EXPENSE.value
        )

    def draw_actual_expenses(self):
        """Draw actual expenses section."""
        self.draw_section_header(
            ExpensesConstants.ACTUAL_SECTION_TEXT.value,
            ExpensesConstants.SECTION_HEADER_SIZE.value,
            ExpensesConstants.START_X_OFFSET.value,
            ExpensesConstants.SECTION_HEADER_COLOR.value,
            ExpensesConstants.LIST_START_OFFSET.value
        )

        filtered_expenses = self.filter_dataframe_by_na(self.expenses, ColumnNames.EXPENSE_AMOUNT.value)
        filtered_expenses = self.filter_df_by_zero(filtered_expenses, ColumnNames.EXPENSE_AMOUNT.value)
        filtered_expenses = self.filter_df_by_date(filtered_expenses, ColumnNames.EXPENSE_DATE.value)

        total_rows = len(filtered_expenses)
        expenses_to_show = filtered_expenses.head(self.actual_rows_to_show)

        if not expenses_to_show.empty:
            self.draw_expense_rows(expenses_to_show, ColumnNames.EXPENSE_DATE.value, ColumnNames.EXPENSE_DESCRIPTION.value, ColumnNames.EXPENSE_NAME.value, ColumnNames.EXPENSE_AMOUNT.value)
            self.start_y += len(expenses_to_show) * ExpensesConstants.ROW_HEIGHT.value

        # Draw Load More button if there are more rows
        has_more = total_rows > self.actual_rows_to_show
        self.actual_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            ExpensesConstants.START_X_OFFSET.value,
            ExpensesConstants.LOAD_MORE_BTN_WIDTH.value,
            ExpensesConstants.LOAD_MORE_BTN_HEIGHT.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            ExpensesConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            ExpensesConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            ExpensesConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Edit Categories button next to Load More button
        self.draw_edit_categories_button(self.actual_load_more_btn_bounds)

        self.start_y += ExpensesConstants.SECTION_SPACING.value

    def draw_planned_expenses(self):
        """Draw planned expenses section."""
        self.draw_section_header(
            ExpensesConstants.PLANNED_SECTION_TEXT.value,
            ExpensesConstants.SECTION_HEADER_SIZE.value,
            ExpensesConstants.START_X_OFFSET.value,
            ExpensesConstants.SECTION_HEADER_COLOR.value,
            ExpensesConstants.LIST_START_OFFSET.value
        )

        if self.planned_expenses.empty:
            return

        filtered_expenses = self.filter_dataframe_by_na(self.planned_expenses, ColumnNames.PLANNED_EXPENSE_AMOUNT.value)
        filtered_expenses = self.filter_df_by_zero(filtered_expenses, ColumnNames.PLANNED_EXPENSE_AMOUNT.value)
        filtered_expenses = self.filter_df_by_future_dates(filtered_expenses, ColumnNames.PLANNED_EXPENSE_DATE.value)

        total_rows = len(filtered_expenses)
        expenses_to_show = filtered_expenses.head(self.planned_rows_to_show)

        if not expenses_to_show.empty:
            self.draw_expense_rows(expenses_to_show, ColumnNames.PLANNED_EXPENSE_DATE.value, ColumnNames.PLANNED_EXPENSE_DESCRIPTION.value, ColumnNames.PLANNED_EXPENSE_NAME.value, ColumnNames.PLANNED_EXPENSE_AMOUNT.value)
            self.start_y += len(expenses_to_show) * ExpensesConstants.ROW_HEIGHT.value

        # Draw Load More button if there are more rows
        has_more = total_rows > self.planned_rows_to_show
        self.planned_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            ExpensesConstants.START_X_OFFSET.value,
            ExpensesConstants.LOAD_MORE_BTN_WIDTH.value,
            ExpensesConstants.LOAD_MORE_BTN_HEIGHT.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            ExpensesConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            ExpensesConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            ExpensesConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            ExpensesConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Add Planned Expense button next to Load More button
        self.draw_add_planned_button(self.planned_load_more_btn_bounds)


    def draw_edit_categories_button(self, load_more_btn_bounds):
        """Draw Edit Categories button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + ExpensesConstants.ACTION_BTN_SPACING.value
            y = load_y
        else:
            # No load more button, position below section with margin
            self.start_y += ExpensesConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
            y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, ExpensesConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(ExpensesConstants.EDIT_CATEGORIES_BTN_TEXT.value, ExpensesConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = ExpensesConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            ExpensesConstants.ACTION_BTN_WIDTH.value,
            ExpensesConstants.ACTION_BTN_HEIGHT.value,
            ExpensesConstants.EDIT_CATEGORIES_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            ExpensesConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            ExpensesConstants.ACTION_BTN_TEXT_SIZE.value,
            ExpensesConstants.ACTION_BTN_TEXT_THICKNESS.value,
            ExpensesConstants.ACTION_BTN_TEXT_COLOR.value,
            ExpensesConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        self.edit_categories_btn_bounds = (x, y, ExpensesConstants.ACTION_BTN_WIDTH.value, ExpensesConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += ExpensesConstants.ACTION_BTN_HEIGHT.value

    def draw_add_planned_button(self, load_more_btn_bounds):
        """Draw Add Planned Expense button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + ExpensesConstants.ACTION_BTN_SPACING.value
            y = load_y
        else:
            # No load more button, position below section with margin
            self.start_y += ExpensesConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + ExpensesConstants.START_X_OFFSET.value
            y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, ExpensesConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(ExpensesConstants.ADD_PLANNED_BTN_TEXT.value, ExpensesConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = ExpensesConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            ExpensesConstants.ACTION_BTN_WIDTH.value,
            ExpensesConstants.ACTION_BTN_HEIGHT.value,
            ExpensesConstants.ADD_PLANNED_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            ExpensesConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            ExpensesConstants.ACTION_BTN_TEXT_SIZE.value,
            ExpensesConstants.ACTION_BTN_TEXT_THICKNESS.value,
            ExpensesConstants.ACTION_BTN_TEXT_COLOR.value,
            ExpensesConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        self.add_planned_btn_bounds = (x, y, ExpensesConstants.ACTION_BTN_WIDTH.value, ExpensesConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += ExpensesConstants.ACTION_BTN_HEIGHT.value

    def draw(self):
        """Draw the expenses view."""
        self.start_y = ExpensesConstants.START_Y.value
        self.draw_title(
            ExpensesConstants.TITLE_TEXT.value,
            ExpensesConstants.TITLE_SIZE.value,
            ExpensesConstants.START_X_OFFSET.value,
            ExpensesConstants.TEXT_PRIMARY.value,
            ExpensesConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_actual_expenses()
        self.draw_planned_expenses()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of expenses content
        """
        return self.start_y + ExpensesConstants.BOTTOM_PADDING.value

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        # Check Edit Categories button
        if self.edit_categories_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.edit_categories_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return "TRANSACTION_EDITOR"

        # Check Add Planned Expense button
        if self.add_planned_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_planned_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                # TODO: Open add planned expense dialog
                return None

        # Check actual expenses Load More button
        if self.actual_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.actual_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.actual_rows_to_show += ExpensesConstants.ROWS_PER_LOAD.value
                return None

        # Check planned expenses Load More button
        if self.planned_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.planned_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.planned_rows_to_show += ExpensesConstants.ROWS_PER_LOAD.value
                return None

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

