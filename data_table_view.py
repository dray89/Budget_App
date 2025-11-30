from abc import ABC, abstractmethod
import pandas as pd
from render_text import TextRenderer
from view_constants import ViewConstants
from helpers import draw_rect


class DataTableView(ABC):
    """Base class for views that display data in table format."""

    def __init__(self, background=None):
        """Initialize the data table view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        self.background = background
        self.text_renderer = TextRenderer()
        self.start_y = 0

    @abstractmethod
    def get_constants(self):
        """Return the constants class for this view.

        Must be implemented by subclasses to provide view-specific constants.
        """
        pass

    def get_row_y(self, idx):
        """Calculate Y position for a row index."""
        constants = self.get_constants()
        return self.start_y + (idx * constants.ROW_HEIGHT.value)

    def draw_row_backgrounds(self, num_rows, start_y):
        """Draw all row backgrounds."""
        constants = self.get_constants()
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + constants.START_X_OFFSET.value

        for idx in range(num_rows):
            row_y = self.get_row_y(idx)
            bg_color = constants.ROW_BG_EVEN.value if idx % 2 == 0 else constants.ROW_BG_ODD.value
            draw_rect(x, row_y, constants.CONTENT_WIDTH.value, constants.ROW_HEIGHT.value, bg_color)

    def draw_dates(self, date_column, start_y):
        """Draw all dates from the date column."""
        constants = self.get_constants()
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + constants.START_X_OFFSET.value
        padding = constants.ROW_PADDING.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, constants.DATE_SIZE.value)

        for idx, date_val in enumerate(date_column):
            row_y = self.get_row_y(idx)
            date_str = date_val.strftime('%Y-%m-%d') if hasattr(date_val, 'strftime') else ('N/A' if pd.isna(date_val) else str(date_val))
            self.text_renderer.draw_text_over_image(date_str, x + padding, row_y + padding, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, constants.TEXT_SECONDARY.value)

    def draw_descriptions(self, description_column, name_column, start_y):
        """Draw all descriptions from the description/name columns."""
        constants = self.get_constants()
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + constants.START_X_OFFSET.value
        padding = constants.ROW_PADDING.value
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, constants.CELL_SIZE.value)

        for idx, (desc, name) in enumerate(zip(description_column, name_column)):
            row_y = self.get_row_y(idx)
            description = desc if pd.notna(desc) else (name if pd.notna(name) else 'N/A')
            self.text_renderer.draw_text_over_image(str(description)[:40], x + constants.DATE_COLUMN_WIDTH.value + padding, row_y + padding, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, constants.TEXT_PRIMARY.value)

    def draw_amounts(self, amount_column, start_y, amount_color=None):
        """Draw all amounts from the amount column."""
        constants = self.get_constants()
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + constants.START_X_OFFSET.value
        padding = constants.ROW_PADDING.value
        color = amount_color or constants.TEXT_EXPENSE.value

        for idx, amount_val in enumerate(amount_column):
            row_y = self.get_row_y(idx)
            amount = amount_val if pd.notna(amount_val) else 0
            amount_str = f"${amount:,.2f}"
            self.text_renderer.draw_text_over_image(amount_str, x + constants.DATE_COLUMN_WIDTH.value + constants.DESCRIPTION_COLUMN_WIDTH.value + padding, row_y + padding, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, color)

    def draw_separators(self, num_rows, start_y):
        """Draw all bottom separators."""
        constants = self.get_constants()
        self.start_y = start_y
        x = ViewConstants.CARD_X.value + constants.START_X_OFFSET.value

        for idx in range(num_rows):
            row_y = self.get_row_y(idx)
            draw_rect(x, row_y + constants.ROW_HEIGHT.value, constants.CONTENT_WIDTH.value, constants.SEPARATOR_HEIGHT.value, constants.SEPARATOR_COLOR.value)

    def draw_data_rows(self, data_to_show, date_column_name, description_column_name, name_column_name, amount_column_name):
        """Draw all data rows (backgrounds, dates, descriptions, amounts, separators)."""
        self.draw_row_backgrounds(len(data_to_show), self.start_y)
        self.draw_dates(data_to_show[date_column_name], self.start_y)
        self.draw_descriptions(data_to_show[description_column_name], data_to_show[name_column_name], self.start_y)
        self.draw_amounts(data_to_show[amount_column_name], self.start_y)
        self.draw_separators(len(data_to_show), self.start_y)

    def get_content_height(self, num_actual_rows, num_planned_rows, max_actual_rows, max_planned_rows):
        """Calculate total content height for scrolling.

        Args:
            num_actual_rows: Number of actual data rows
            num_planned_rows: Number of planned data rows
            max_actual_rows: Maximum rows to display for actual section
            max_planned_rows: Maximum rows to display for planned section

        Returns:
            Total height of content
        """
        constants = self.get_constants()
        actual_count = min(num_actual_rows, max_actual_rows)
        planned_count = min(num_planned_rows, max_planned_rows)

        total_height = (
            constants.ACTUAL_SECTION_Y.value +
            constants.LIST_START_OFFSET.value +
            (actual_count * constants.ROW_HEIGHT.value) +
            constants.SECTION_SPACING.value +
            constants.LIST_START_OFFSET.value +
            (planned_count * constants.ROW_HEIGHT.value)
        )

        return total_height
