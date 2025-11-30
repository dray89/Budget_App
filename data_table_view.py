import pandas as pd
from render_text import TextRenderer
from view_constants import ViewConstants
from helpers import draw_rect


class DataTableView:
    """Base class for views that display data in table format."""

    def __init__(self, background=None):
        """Initialize the data table view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        self.background = background
        self.text_renderer = TextRenderer()
        self.start_y = 0

    def get_row_y(self, idx, row_height):
        """Calculate Y position for a row index."""
        return self.start_y + (idx * row_height)

    def draw_row_backgrounds(self, num_rows, start_y, x, content_width, row_height, row_bg_even, row_bg_odd):
        """Draw all row backgrounds."""
        self.start_y = start_y

        for idx in range(num_rows):
            row_y = self.get_row_y(idx, row_height)
            bg_color = row_bg_even if idx % 2 == 0 else row_bg_odd
            draw_rect(x, row_y, content_width, row_height, bg_color)

    def draw_dates(self, date_column, start_y, x, row_height, date_size, text_secondary):
        """Draw all dates from the date column."""
        self.start_y = start_y
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, date_size)

        for idx, date_val in enumerate(date_column):
            row_y = self.get_row_y(idx, row_height)
            date_str = date_val.strftime('%Y-%m-%d') if hasattr(date_val, 'strftime') else ('N/A' if pd.isna(date_val) else str(date_val))
            self.text_renderer.draw_text_over_image(date_str, x, row_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, text_secondary)

    def draw_descriptions(self, description_column, name_column, start_y, x, row_height, cell_size, text_primary):
        """Draw all descriptions from the description/name columns."""
        self.start_y = start_y
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, cell_size)

        for idx, (desc, name) in enumerate(zip(description_column, name_column)):
            row_y = self.get_row_y(idx, row_height)
            description = desc if pd.notna(desc) else (name if pd.notna(name) else 'N/A')
            self.text_renderer.draw_text_over_image(str(description)[:40], x, row_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, text_primary)

    def draw_amounts(self, amount_column, start_y, x, row_height, amount_color):
        """Draw all amounts from the amount column."""
        self.start_y = start_y

        for idx, amount_val in enumerate(amount_column):
            row_y = self.get_row_y(idx, row_height)
            amount = amount_val if pd.notna(amount_val) else 0
            amount_str = f"${amount:,.2f}"
            self.text_renderer.draw_text_over_image(amount_str, x, row_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, amount_color)

    def draw_separators(self, num_rows, start_y, x, row_height, content_width, separator_height, separator_color):
        """Draw all bottom separators."""
        self.start_y = start_y

        for idx in range(num_rows):
            row_y = self.get_row_y(idx, row_height)
            draw_rect(x, row_y + row_height, content_width, separator_height, separator_color)

    def draw_data_rows(self, data_to_show, date_column_name, description_column_name, name_column_name, amount_column_name,
                       x, content_width, row_height, row_bg_even, row_bg_odd,
                       date_x, date_size, text_secondary,
                       desc_x, cell_size, text_primary,
                       amount_x, amount_color):
        """Draw all data rows (backgrounds, dates, descriptions, amounts, separators)."""
        self.draw_row_backgrounds(len(data_to_show), self.start_y, x, content_width, row_height, row_bg_even, row_bg_odd)
        self.draw_dates(data_to_show[date_column_name], self.start_y, date_x, row_height, date_size, text_secondary)
        self.draw_descriptions(data_to_show[description_column_name], data_to_show[name_column_name], self.start_y, desc_x, row_height, cell_size, text_primary)
        self.draw_amounts(data_to_show[amount_column_name], self.start_y, amount_x, row_height, amount_color)


    def get_content_height(self, num_rows, row_height):
        """Calculate total content height for scrolling.

        Args:
            num_rows: Number of data rows
            row_height: Height of each row

        Returns:
            Total height of content
        """
        return num_rows * row_height

    def filter_df_by_date(self, df, column):
        return df[df[column] <= self.today]

    def filter_dataframe_by_na(self, df, column):
        return df[df[column].notnull()]

    def filter_df_by_zero(self, df, column):
        return df[df[column] != 0]

    def filter_df_by_future_dates(self, df, column):
        return  df[df[column] >= self.today]

