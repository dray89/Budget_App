from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
import gl_wrapper as gl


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


class Expenses:
    """Expenses view showing actual and planned expenses."""

    def __init__(self, data=None, background=None):
        """Initialize the expenses view.

        Args:
            data: Dictionary with 'actual' and 'planned' expense lists
            background: The shared Background instance for text cutout effects
        """
        self.background = background
        self.text_renderer = TextRenderer()

        if data is None:
            data = {'actual': [], 'planned': []}

        self.actual_expenses = data.get('actual', [])
        self.planned_expenses = data.get('planned', [])

        # Load back button
        self.back_btn_texture = gl.load_texture(
            resource_path(ExpensesConstants.BACK_BTN_ICON.value),
            transpose=True
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + ExpensesConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = ExpensesConstants.BACK_BTN_Y_OFFSET.value

    def get_data(self):
        """Get current expenses data."""
        return {
            'actual': self.actual_expenses,
            'planned': self.planned_expenses
        }

    def update_data(self, data: dict):
        """Update expenses data.

        Args:
            data: Dictionary with 'actual' and 'planned' expense lists
        """
        self.actual_expenses = data.get('actual', [])
        self.planned_expenses = data.get('planned', [])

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

        # Date
        date_str = expense.get('date', 'N/A')
        if hasattr(date_str, 'strftime'):
            date_str = date_str.strftime('%Y-%m-%d')

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            ExpensesConstants.DATE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            str(date_str),
            x + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            ExpensesConstants.TEXT_SECONDARY.value
        )

        # Description
        description = expense.get('description', expense.get('name', 'Unknown'))

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            ExpensesConstants.CELL_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            str(description)[:40],  # Truncate long descriptions
            x + ExpensesConstants.DATE_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            ExpensesConstants.TEXT_PRIMARY.value
        )

        # Amount
        amount = abs(expense.get('amount', 0))  # Show as positive
        amount_str = f"${amount:,.2f}"

        self.text_renderer.draw_text_over_image(
            amount_str,
            x + ExpensesConstants.DATE_COLUMN_WIDTH.value + ExpensesConstants.DESCRIPTION_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            ExpensesConstants.TEXT_EXPENSE.value
        )

        # Bottom separator
        draw_rect(
            x,
            y + ExpensesConstants.ROW_HEIGHT.value,
            ExpensesConstants.CONTENT_WIDTH.value,
            ExpensesConstants.SEPARATOR_HEIGHT.value,
            ExpensesConstants.SEPARATOR_COLOR.value
        )

    def draw_actual_expenses(self):
        """Draw actual expenses section."""
        section_y = ViewConstants.CARD_Y.value + ExpensesConstants.ACTUAL_SECTION_Y.value
        self.draw_section_header(ExpensesConstants.ACTUAL_SECTION_TEXT.value, section_y)

        # Draw up to MAX_ACTUAL_ROWS
        start_y = section_y + ExpensesConstants.LIST_START_OFFSET.value
        expenses_to_show = self.actual_expenses[:ExpensesConstants.MAX_ACTUAL_ROWS.value]

        for idx, expense in enumerate(expenses_to_show):
            row_y = start_y + (idx * ExpensesConstants.ROW_HEIGHT.value)
            self.draw_expense_row(expense, idx, row_y)

    def draw_planned_expenses(self):
        """Draw planned expenses section."""
        section_y = ViewConstants.CARD_Y.value + ExpensesConstants.PLANNED_SECTION_Y.value
        self.draw_section_header(ExpensesConstants.PLANNED_SECTION_TEXT.value, section_y)

        # Draw up to MAX_PLANNED_ROWS
        start_y = section_y + ExpensesConstants.LIST_START_OFFSET.value
        expenses_to_show = self.planned_expenses[:ExpensesConstants.MAX_PLANNED_ROWS.value]

        for idx, expense in enumerate(expenses_to_show):
            row_y = start_y + (idx * ExpensesConstants.ROW_HEIGHT.value)
            self.draw_expense_row(expense, idx, row_y)

    def draw_back_button(self):
        """Draw the back button."""
        from helpers import draw_texture
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            ExpensesConstants.BACK_BTN_WIDTH.value,
            ExpensesConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the expenses view."""
        self.draw_back_button()
        self.draw_title()
        self.draw_actual_expenses()
        self.draw_planned_expenses()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of expenses content
        """
        actual_count = min(len(self.actual_expenses), ExpensesConstants.MAX_ACTUAL_ROWS.value)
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
