from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
import gl_wrapper as gl
import numpy as np
import pandas as pd


class IncomeConstants(Enum):
    """Income screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_Y = 40
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Income"

    # Section headers
    SECTION_HEADER_SIZE = 18
    ACTUAL_SECTION_Y = 100
    SCHEDULED_SECTION_Y = 380
    ACTUAL_SECTION_TEXT = "Actual Income"
    SCHEDULED_SECTION_TEXT = "Scheduled Income"

    # Transaction list
    LIST_START_OFFSET = 40
    ROW_HEIGHT = 60
    ROW_PADDING = 15
    SEPARATOR_HEIGHT = 1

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

    # Back button
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 20
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "Welcome"

    # Display limits
    MAX_ACTUAL_ROWS = 5
    MAX_SCHEDULED_ROWS = 3


class Income:
    """Income view showing actual and scheduled income."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the income view.

        Args:
            income: Income data as DataFrame
            expenses: Expenses data as DataFrame
            planned_expenses: Planned expenses data as DataFrame
            background: The shared Background instance for text cutout effects
        """
        self.background = background
        self.text_renderer = TextRenderer()
        self.income = income if income is not None else pd.DataFrame()
        self.expenses = expenses if expenses is not None else pd.DataFrame()

        if data is None:
            data = {'actual': [], 'scheduled': []}

        self.actual_income = data.get('actual', [])
        self.scheduled_income = data.get('scheduled', [])

        # Load back button
        self.back_btn_texture = gl.load_texture(
            resource_path(IncomeConstants.BACK_BTN_ICON.value),
            transpose=True
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + IncomeConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = IncomeConstants.BACK_BTN_Y_OFFSET.value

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

    def draw_title(self):
        """Draw the income title."""
        x = ViewConstants.CARD_X.value + IncomeConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + IncomeConstants.TITLE_Y.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            IncomeConstants.TITLE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            IncomeConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            IncomeConstants.TEXT_PRIMARY.value
        )

    def draw_section_header(self, text: str, y: float):
        """Draw a section header.

        Args:
            text: Header text
            y: Y position
        """
        x = ViewConstants.CARD_X.value + IncomeConstants.START_X_OFFSET.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            IncomeConstants.SECTION_HEADER_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            IncomeConstants.SECTION_HEADER_COLOR.value
        )

    def draw_income_row(self, income: dict, row_index: int, y: float):
        """Draw a single income row.

        Args:
            income: Income dictionary with date, description, amount
            row_index: Index of row for alternating colors
            y: Y position for the row
        """
        x = ViewConstants.CARD_X.value + IncomeConstants.START_X_OFFSET.value
        padding = IncomeConstants.ROW_PADDING.value

        # Row background (alternating colors)
        bg_color = IncomeConstants.ROW_BG_EVEN.value if row_index % 2 == 0 else IncomeConstants.ROW_BG_ODD.value
        draw_rect(
            x,
            y,
            IncomeConstants.CONTENT_WIDTH.value,
            IncomeConstants.ROW_HEIGHT.value,
            bg_color
        )

        # Date
        date_str = income.get('date', 'N/A')
        if hasattr(date_str, 'strftime'):
            date_str = date_str.strftime('%Y-%m-%d')

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            IncomeConstants.DATE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            str(date_str),
            x + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            IncomeConstants.TEXT_SECONDARY.value
        )

        # Description
        description = income.get('description', income.get('name', 'Unknown'))

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            IncomeConstants.CELL_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            str(description)[:40],  # Truncate long descriptions
            x + IncomeConstants.DATE_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            IncomeConstants.TEXT_PRIMARY.value
        )

        # Amount
        amount = abs(income.get('amount', 0))  # Show as positive
        amount_str = f"+${amount:,.2f}"

        self.text_renderer.draw_text_over_image(
            amount_str,
            x + IncomeConstants.DATE_COLUMN_WIDTH.value + IncomeConstants.DESCRIPTION_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            IncomeConstants.TEXT_INCOME.value
        )

        # Bottom separator
        draw_rect(
            x,
            y + IncomeConstants.ROW_HEIGHT.value,
            IncomeConstants.CONTENT_WIDTH.value,
            IncomeConstants.SEPARATOR_HEIGHT.value,
            IncomeConstants.SEPARATOR_COLOR.value
        )

    def draw_actual_income(self):
        """Draw actual income section."""
        section_y = ViewConstants.CARD_Y.value + IncomeConstants.ACTUAL_SECTION_Y.value
        self.draw_section_header(IncomeConstants.ACTUAL_SECTION_TEXT.value, section_y)

        # Draw up to MAX_ACTUAL_ROWS
        start_y = section_y + IncomeConstants.LIST_START_OFFSET.value
        income_to_show = self.actual_income[:IncomeConstants.MAX_ACTUAL_ROWS.value]

        for idx, income in enumerate(income_to_show):
            row_y = start_y + (idx * IncomeConstants.ROW_HEIGHT.value)
            self.draw_income_row(income, idx, row_y)

    def draw_scheduled_income(self):
        """Draw scheduled income section."""
        section_y = ViewConstants.CARD_Y.value + IncomeConstants.SCHEDULED_SECTION_Y.value
        self.draw_section_header(IncomeConstants.SCHEDULED_SECTION_TEXT.value, section_y)

        # Draw up to MAX_SCHEDULED_ROWS
        start_y = section_y + IncomeConstants.LIST_START_OFFSET.value
        income_to_show = self.scheduled_income[:IncomeConstants.MAX_SCHEDULED_ROWS.value]

        for idx, income in enumerate(income_to_show):
            row_y = start_y + (idx * IncomeConstants.ROW_HEIGHT.value)
            self.draw_income_row(income, idx, row_y)

    def draw_back_button(self):
        """Draw the back button."""
        from helpers import draw_texture
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            IncomeConstants.BACK_BTN_WIDTH.value,
            IncomeConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the income view."""
        self.draw_back_button()
        self.draw_title()
        self.draw_actual_income()
        self.draw_scheduled_income()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of income content
        """
        actual_count = min(len(self.actual_income), IncomeConstants.MAX_ACTUAL_ROWS.value)
        scheduled_count = min(len(self.scheduled_income), IncomeConstants.MAX_SCHEDULED_ROWS.value)

        return (
            IncomeConstants.SCHEDULED_SECTION_Y.value +
            IncomeConstants.LIST_START_OFFSET.value +
            (scheduled_count * IncomeConstants.ROW_HEIGHT.value) +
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
        if (self.back_btn_x <= x <= self.back_btn_x + IncomeConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + IncomeConstants.BACK_BTN_HEIGHT.value):
            return IncomeConstants.BACK_BTN_DEST.value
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
