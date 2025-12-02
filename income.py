from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from data_table_view import DataTableView
from column_names import ColumnNames, DBColumnNames, TransactionType
from mock_data_source import MockDataSource
from datetime import datetime
import gl_wrapper as gl
import numpy as np
import pandas as pd


class IncomeConstants(Enum):
    """Income screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Category filtering
    CATEGORY_FILTER = "%REFUND%"

    # Title
    TITLE_Y = 40
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Income"
    TITLE_BOTTOM_MARGIN = 30 

    # Section headers
    SECTION_HEADER_SIZE = 18
    ACTUAL_SECTION_TEXT = "Deposits"
    SCHEDULED_SECTION_TEXT = "Scheduled Deposits"

    # Transaction list
    LIST_START_OFFSET = 40
    ROW_HEIGHT = 60
    ROW_PADDING_X = 15
    ROW_PADDING_Y = 15
    SEPARATOR_HEIGHT = 1
    SECTION_SPACING = 60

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
    TEXT_INCOME = (34, 139, 34, 255)  # Green for income
    ROW_BG_EVEN = (0.98, 0.98, 0.98, 1)
    ROW_BG_ODD = (1, 1, 1, 1)
    SEPARATOR_COLOR = (0.9, 0.9, 0.9, 1)
    HEADER_BG = (0.95, 0.95, 0.95, 1)
    SECTION_HEADER_COLOR = (21, 101, 192, 255)  # Blue accent

    # Display limits
    INITIAL_ACTUAL_ROWS = 5
    INITIAL_SCHEDULED_ROWS = 3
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
    ADD_PLANNED_BTN_TEXT = "Add Planned Income"
    ACTION_BTN_TEXT_SIZE = 14
    ACTION_BTN_TEXT_OFFSET_Y = 13
    ACTION_BTN_TEXT_THICKNESS = 2
    ACTION_BTN_TEXT_COLOR = (255, 255, 255, 255)
    ACTION_BTN_SHADOW_COLOR = (80, 80, 80, 255)

    START_Y = TITLE_Y + 50
    BOTTOM_PADDING = 50 

class Income(DataTableView):
    """Income view showing actual and scheduled income."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the income view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()

        # Load income data from data source
        data_source = MockDataSource()
        self.income = data_source.income

        self.start_y = IncomeConstants.START_Y.value

        # Track how many rows to display
        self.actual_rows_to_show = IncomeConstants.INITIAL_ACTUAL_ROWS.value
        self.scheduled_rows_to_show = IncomeConstants.INITIAL_SCHEDULED_ROWS.value

        # Track button positions for click handling
        self.actual_load_more_btn_bounds = None
        self.scheduled_load_more_btn_bounds = None
        self.edit_categories_btn_bounds = None
        self.add_planned_btn_bounds = None 

    def get_data(self):
        """Get current income data."""
        return {
            'actual': self.actual_income,
            'scheduled': self.scheduled_income
        }

    def update_data(self, data: dict):
        """Update income data.

        Args:
            data: Dictionary with 'actual' and 'scheduled' income lists
        """
        self.actual_income = data.get('actual', [])
        self.scheduled_income = data.get('scheduled', [])

    def draw_income_rows(self, income_to_show, date_col, desc_col, name_col, amount_col):
        """Draw income rows using base class draw_data_rows."""
        x = ViewConstants.CARD_X.value + IncomeConstants.START_X_OFFSET.value
        pad_x = IncomeConstants.ROW_PADDING_X.value
        pad_y = IncomeConstants.ROW_PADDING_Y.value

        date_x = x + pad_x
        desc_x = x + IncomeConstants.DATE_COLUMN_WIDTH.value + pad_x
        amount_x = x + IncomeConstants.DATE_COLUMN_WIDTH.value + IncomeConstants.DESCRIPTION_COLUMN_WIDTH.value + pad_x

        self.draw_data_rows(
            income_to_show,
            date_col,
            desc_col,
            name_col,
            amount_col,
            x,
            IncomeConstants.CONTENT_WIDTH.value,
            IncomeConstants.ROW_HEIGHT.value,
            IncomeConstants.ROW_BG_EVEN.value,
            IncomeConstants.ROW_BG_ODD.value,
            date_x,
            IncomeConstants.DATE_SIZE.value,
            IncomeConstants.TEXT_SECONDARY.value,
            desc_x,
            IncomeConstants.CELL_SIZE.value,
            IncomeConstants.TEXT_PRIMARY.value,
            amount_x,
            IncomeConstants.TEXT_INCOME.value
        )

    def draw_actual_income(self):
        """Draw actual income section."""
        self.draw_section_header(
            IncomeConstants.ACTUAL_SECTION_TEXT.value,
            IncomeConstants.SECTION_HEADER_SIZE.value,
            IncomeConstants.START_X_OFFSET.value,
            IncomeConstants.SECTION_HEADER_COLOR.value,
            IncomeConstants.LIST_START_OFFSET.value
        )

        filtered_income = self.filter_dataframe_by_na(self.income, ColumnNames.INCOME_AMOUNT.value)
        filtered_income = self.filter_df_by_zero(filtered_income, ColumnNames.INCOME_AMOUNT.value)
        filtered_income = self.filter_df_by_date(filtered_income, ColumnNames.INCOME_DATE_AVAILABLE.value)

        total_rows = len(filtered_income)
        income_to_show = filtered_income.head(self.actual_rows_to_show)

        if not income_to_show.empty:
            self.draw_income_rows(income_to_show, ColumnNames.INCOME_DATE_AVAILABLE.value, ColumnNames.INCOME_DESCRIPTION.value, ColumnNames.INCOME_NAME.value, ColumnNames.INCOME_AMOUNT.value)
            self.start_y += len(income_to_show) * IncomeConstants.ROW_HEIGHT.value

        # Draw Load More button if there are more rows
        has_more = total_rows > self.actual_rows_to_show
        self.actual_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            IncomeConstants.START_X_OFFSET.value,
            IncomeConstants.LOAD_MORE_BTN_WIDTH.value,
            IncomeConstants.LOAD_MORE_BTN_HEIGHT.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            IncomeConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            IncomeConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            IncomeConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Edit Categories button next to Load More button
        self.draw_edit_categories_button(self.actual_load_more_btn_bounds)

        self.start_y += IncomeConstants.SECTION_SPACING.value

    def draw_scheduled_income(self):
        """Draw scheduled income section."""
        self.draw_section_header(
            IncomeConstants.SCHEDULED_SECTION_TEXT.value,
            IncomeConstants.SECTION_HEADER_SIZE.value,
            IncomeConstants.START_X_OFFSET.value,
            IncomeConstants.SECTION_HEADER_COLOR.value,
            IncomeConstants.LIST_START_OFFSET.value
        )

        filtered_income = self.filter_dataframe_by_na(self.income, ColumnNames.INCOME_AMOUNT.value)
        filtered_income = self.filter_df_by_zero(filtered_income, ColumnNames.INCOME_AMOUNT.value)
        filtered_income = self.filter_df_by_future_dates(filtered_income, ColumnNames.INCOME_DATE_AVAILABLE.value)

        total_rows = len(filtered_income)
        income_to_show = filtered_income.head(self.scheduled_rows_to_show)

        if not income_to_show.empty:
            self.draw_income_rows(income_to_show, ColumnNames.INCOME_DATE_AVAILABLE.value, ColumnNames.INCOME_DESCRIPTION.value, ColumnNames.INCOME_NAME.value, ColumnNames.INCOME_AMOUNT.value)
            self.start_y += len(income_to_show) * IncomeConstants.ROW_HEIGHT.value

        # Draw Load More button if there are more rows
        has_more = total_rows > self.scheduled_rows_to_show
        self.scheduled_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            IncomeConstants.START_X_OFFSET.value,
            IncomeConstants.LOAD_MORE_BTN_WIDTH.value,
            IncomeConstants.LOAD_MORE_BTN_HEIGHT.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            IncomeConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            IncomeConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            IncomeConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            IncomeConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Add Planned Income button next to Load More button
        self.draw_add_planned_button(self.scheduled_load_more_btn_bounds)

    def draw_edit_categories_button(self, load_more_btn_bounds):
        """Draw Edit Categories button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + IncomeConstants.ACTION_BTN_SPACING.value
            y = load_y
        else:
            # No load more button, position below section with margin
            self.start_y += IncomeConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + IncomeConstants.START_X_OFFSET.value
            y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, IncomeConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(IncomeConstants.EDIT_CATEGORIES_BTN_TEXT.value, IncomeConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = IncomeConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            IncomeConstants.ACTION_BTN_WIDTH.value,
            IncomeConstants.ACTION_BTN_HEIGHT.value,
            IncomeConstants.EDIT_CATEGORIES_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            IncomeConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            IncomeConstants.ACTION_BTN_TEXT_SIZE.value,
            IncomeConstants.ACTION_BTN_TEXT_THICKNESS.value,
            IncomeConstants.ACTION_BTN_TEXT_COLOR.value,
            IncomeConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        self.edit_categories_btn_bounds = (x, y, IncomeConstants.ACTION_BTN_WIDTH.value, IncomeConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += IncomeConstants.ACTION_BTN_HEIGHT.value

    def draw_add_planned_button(self, load_more_btn_bounds):
        """Draw Add Planned Income button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + IncomeConstants.ACTION_BTN_SPACING.value
            y = load_y
        else:
            # No load more button, position below section with margin
            self.start_y += IncomeConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + IncomeConstants.START_X_OFFSET.value
            y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, IncomeConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(IncomeConstants.ADD_PLANNED_BTN_TEXT.value, IncomeConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = IncomeConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            IncomeConstants.ACTION_BTN_WIDTH.value,
            IncomeConstants.ACTION_BTN_HEIGHT.value,
            IncomeConstants.ADD_PLANNED_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            IncomeConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            IncomeConstants.ACTION_BTN_TEXT_SIZE.value,
            IncomeConstants.ACTION_BTN_TEXT_THICKNESS.value,
            IncomeConstants.ACTION_BTN_TEXT_COLOR.value,
            IncomeConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        self.add_planned_btn_bounds = (x, y, IncomeConstants.ACTION_BTN_WIDTH.value, IncomeConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += IncomeConstants.ACTION_BTN_HEIGHT.value

    def draw(self):
        """Draw the income view."""
        self.start_y = IncomeConstants.START_Y.value
        self.draw_title(
            IncomeConstants.TITLE_TEXT.value,
            IncomeConstants.TITLE_SIZE.value,
            IncomeConstants.START_X_OFFSET.value,
            IncomeConstants.TEXT_PRIMARY.value,
            IncomeConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_actual_income()
        self.draw_scheduled_income()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of income content
        """
        return self.start_y + IncomeConstants.BOTTOM_PADDING.value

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

        # Check Add Planned Income button
        if self.add_planned_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_planned_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                # TODO: Open add planned income dialog
                return None

        # Check actual income Load More button
        if self.actual_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.actual_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.actual_rows_to_show += IncomeConstants.ROWS_PER_LOAD.value
                return None

        # Check scheduled income Load More button
        if self.scheduled_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.scheduled_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.scheduled_rows_to_show += IncomeConstants.ROWS_PER_LOAD.value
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
