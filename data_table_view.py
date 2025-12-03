import pandas as pd
from render_text import TextRenderer
from view_constants import ViewConstants
from helpers import draw_rect, draw_button_cutout, calculate_text_width
from column_names import DBColumnNames
from selectable_list import SelectableList
from enum import Enum

class DataTableConstants(Enum):
    LIST_START_OFFSET = 20
    ROW_HEIGHT = 30 

class DataTableView:
    """Base class for views that display data in table format with category editing."""

    def __init__(self, background=None):
        """Initialize the data table view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        self.start_y = 0
        self.text_renderer = TextRenderer()
        self.background = background
        self.selectable_lists = []

    def get_row_y(self, idx, row_height):
        """Calculate Y position for a row index."""
        return self.start_y + (idx * row_height)

    def draw_row_backgrounds(self, num_rows, start_y, x, content_width, row_height, row_bg_even, row_bg_odd):
        """Draw all row backgrounds."""
        for idx in range(num_rows):
            row_y = self.get_row_y(idx, row_height)
            bg_color = row_bg_even if idx % 2 == 0 else row_bg_odd
            draw_rect(x, row_y, content_width, row_height, bg_color)

    def draw_dates(self, date_column, start_y, x, row_height, date_size, text_secondary):
        """Draw all dates from the date column."""
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, date_size)

        for idx, date_val in enumerate(date_column):
            row_y = self.get_row_y(idx, row_height)
            date_str = date_val.strftime('%Y-%m-%d') if hasattr(date_val, 'strftime') else ('N/A' if pd.isna(date_val) else str(date_val))
            self.text_renderer.draw_text_over_image(date_str, x, row_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, text_secondary)

    def draw_descriptions(self, description_column, name_column, start_y, x, row_height, cell_size, text_primary):
        """Draw all descriptions from the description/name columns."""
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, cell_size)

        for idx, (desc, name) in enumerate(zip(description_column, name_column)):
            row_y = self.get_row_y(idx, row_height)
            description = desc if pd.notna(desc) else (name if pd.notna(name) else 'N/A')
            self.text_renderer.draw_text_over_image(str(description)[:40], x, row_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, text_primary)

    def draw_amounts(self, amount_column, start_y, x, row_height, amount_color):
        """Draw all amounts from the amount column."""
        for idx, amount_val in enumerate(amount_column):
            row_y = self.get_row_y(idx, row_height)
            amount = amount_val if pd.notna(amount_val) else 0
            amount_str = f"${amount:,.2f}"
            self.text_renderer.draw_text_over_image(amount_str, x, row_y, ViewConstants.WINDOW_WIDTH.value, ViewConstants.WINDOW_HEIGHT.value, amount_color)

    def format_transaction_rows(self, data_df):
        """Format transaction dataframe rows for SelectableList display.

        Args:
            data_df: DataFrame of transactions

        Returns:
            List of formatted strings for display
        """
        # Custom logging logic: Formatting transaction rows for display
        formatted = []
        for _, row in data_df.iterrows():
            date_val = row[DBColumnNames.DATE.value]
            date_str = date_val.strftime('%m/%d/%Y') if hasattr(date_val, 'strftime') else 'N/A'
            merchant = row[DBColumnNames.MERCHANT_NAME.value] if pd.notna(row[DBColumnNames.MERCHANT_NAME.value]) else 'N/A'
            amount = abs(row[DBColumnNames.AMOUNT.value]) if pd.notna(row[DBColumnNames.AMOUNT.value]) else 0
            formatted.append(f"{date_str}  {merchant}  ${amount:,.2f}")
        return formatted

    def draw_data_rows(self, data_to_show,
                       x, content_width, row_height, row_bg_even, row_bg_odd,
                       date_x, date_size, text_secondary,
                       desc_x, cell_size, text_primary,
                       amount_x, amount_color):
        """Draw all data rows using SelectableList component."""
        # Custom logging logic: Drawing data rows with SelectableList

        if data_to_show.empty:
            return

        # Format data for SelectableList
        options = self.format_transaction_rows(data_to_show)

        # Create SelectableList
        selectable_list = SelectableList(
            x,
            self.start_y,
            content_width,
            options,
            self.background
        )
        selectable_list.items_to_show = len(data_to_show)
        selectable_list.draw()

        # Store for click handling
        self.selectable_lists.append(selectable_list)

        self.start_y += len(data_to_show) * DataTableConstants.ROW_HEIGHT.value + 15

        return selectable_list


    def get_content_height(self, num_rows, row_height):
        """Calculate total content height for scrolling.

        Args:
            num_rows: Number of data rows
            row_height: Height of each row

        Returns:
            Total height of content
        """
        return num_rows * row_height

    def filter_df_by_category(self, df, category_column, category_value):
        """Filter dataframe by category value.

        Args:
            df: DataFrame to filter
            category_column: Name of category column
            category_value: Category value to filter for (case-insensitive)

        Returns:
            Filtered DataFrame
        """
        if df.empty:
            return df

        return df[df[category_column].str.upper() == category_value.upper()]

    def filter_df_exclude_category_pattern(self, df, category_column, pattern):
        """Exclude rows where category matches pattern.

        Args:
            df: DataFrame to filter
            category_column: Name of category column
            pattern: Pattern to exclude (case-insensitive, use % as wildcard)

        Returns:
            Filtered DataFrame
        """
        if df.empty:
            return df

        # Convert SQL-style % wildcard to regex
        regex_pattern = pattern.replace('%', '.*').upper()
        return df[~df[category_column].str.upper().str.match(regex_pattern)]

    def draw_title(self, title_text, title_size, start_x_offset, text_color, title_bottom_margin):
        """Draw a view title.

        Args:
            title_text: Text to display
            title_size: Font size for title
            start_x_offset: X offset from card edge
            text_color: RGBA color tuple for text
            title_bottom_margin: Margin below title
        """
        x = ViewConstants.CARD_X.value + start_x_offset
        y = self.start_y

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, title_size)

        self.text_renderer.draw_text_over_image(
            title_text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            text_color
        )

        self.start_y += title_size + title_bottom_margin

    def handle_list_click(self, x: float, y: float) -> bool:
        """Handle clicks on selectable lists.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            True if a list item was clicked, False otherwise
        """
        # Custom logging logic: Handling list click
        for selectable_list in self.selectable_lists:
            if selectable_list.handle_click(x, y):
                return True
        return False

    def handle_list_mouse_move(self, x: float, y: float):
        """Handle mouse movement over selectable lists.

        Args:
            x: Mouse X position
            y: Mouse Y position
        """
        # Custom logging logic: Handling list mouse move
        for selectable_list in self.selectable_lists:
            selectable_list.handle_mouse_move(x, y)

    def draw_section_header(self, text, section_header_size, start_x_offset, section_header_color):
        """Draw a section header.

        Args:
            text: Header text to display
            section_header_size: Font size for section header
            start_x_offset: X offset from card edge
            section_header_color: RGBA color tuple for header text
            list_start_offset: Offset after header before list starts
        """
        x = ViewConstants.CARD_X.value + start_x_offset
        y = self.start_y

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, section_header_size)

        self.text_renderer.draw_text_over_image(
            text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            section_header_color
        )

        self.start_y += section_header_size + DataTableConstants.LIST_START_OFFSET.value

    def draw_load_more_button(self, has_more_rows, start_x_offset, btn_width, btn_height,
                               btn_text, btn_text_size, text_offset_y, text_thickness,
                               text_color, shadow_color, margin_top, margin_bottom):
        """Draw Load More button and return its bounds.

        Args:
            has_more_rows: Whether there are more rows to load
            start_x_offset: X offset from card edge
            btn_width: Button width
            btn_height: Button height
            btn_text: Button text
            btn_text_size: Font size for button text
            text_offset_y: Y offset for text within button
            text_thickness: Thickness for 3D text effect
            text_color: RGBA color for text
            shadow_color: RGBA color for shadow
            margin_top: Margin above button
            margin_bottom: Margin below button

        Returns:
            Tuple of (x, y, width, height) or None if not shown
        """
        if not has_more_rows:
            return None

        btn_x = ViewConstants.CARD_X.value + start_x_offset
        btn_y = self.start_y

        # Calculate text width for centering
        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, btn_text_size)
        text_width = calculate_text_width(btn_text, btn_text_size, font)
        text_x = btn_width / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            btn_width,
            btn_height,
            btn_text,
            text_width,
            font,
            text_x,
            text_offset_y,
            btn_text_size,
            text_thickness,
            text_color,
            shadow_color
        )

        self.start_y += btn_height + margin_bottom

        return (btn_x, btn_y, btn_width, btn_height)

