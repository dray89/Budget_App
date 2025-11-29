from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
import gl_wrapper as gl


class TransactionsConstants(Enum):
    """Transactions screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_Y = 40
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Transactions"

    # Transaction list
    LIST_START_Y = 120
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
    TEXT_POSITIVE = (34, 139, 34, 255)  # Green for income
    TEXT_NEGATIVE = (220, 53, 69, 255)  # Red for expenses
    ROW_BG_EVEN = (0.98, 0.98, 0.98, 1)
    ROW_BG_ODD = (1, 1, 1, 1)
    SEPARATOR_COLOR = (0.9, 0.9, 0.9, 1)
    HEADER_BG = (0.95, 0.95, 0.95, 1)

    # Back button
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 20
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "Welcome"


class Transactions:
    """Transactions view showing list of transactions."""

    def __init__(self, data=None, background=None):
        """Initialize the transactions view.

        Args:
            data: List of transaction dictionaries
            background: The shared Background instance for text cutout effects
        """
        self.background = background
        self.text_renderer = TextRenderer()
        self.transactions = data or []

        # Load back button
        self.back_btn_texture = gl.load_texture(
            resource_path(TransactionsConstants.BACK_BTN_ICON.value),
            transpose=True
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + TransactionsConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = TransactionsConstants.BACK_BTN_Y_OFFSET.value

    def get_data(self):
        """Get current transactions data."""
        return self.transactions

    def update_data(self, transactions: list):
        """Update transactions list.

        Args:
            transactions: List of transaction dictionaries
        """
        self.transactions = transactions

    def draw_title(self):
        """Draw the transactions title."""
        x = ViewConstants.CARD_X.value + TransactionsConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + TransactionsConstants.TITLE_Y.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            TransactionsConstants.TITLE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            TransactionsConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TransactionsConstants.TEXT_PRIMARY.value
        )

    def draw_header(self):
        """Draw the table header."""
        x = ViewConstants.CARD_X.value + TransactionsConstants.START_X_OFFSET.value
        y = ViewConstants.CARD_Y.value + TransactionsConstants.LIST_START_Y.value

        # Header background
        draw_rect(
            x,
            y,
            TransactionsConstants.CONTENT_WIDTH.value,
            TransactionsConstants.ROW_HEIGHT.value,
            TransactionsConstants.HEADER_BG.value
        )

        # Column headers
        padding = TransactionsConstants.ROW_PADDING.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            TransactionsConstants.HEADER_SIZE.value
        )

        # Date header
        self.text_renderer.draw_text_over_image(
            "Date",
            x + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TransactionsConstants.TEXT_SECONDARY.value
        )

        # Description header
        self.text_renderer.draw_text_over_image(
            "Description",
            x + TransactionsConstants.DATE_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TransactionsConstants.TEXT_SECONDARY.value
        )

        # Amount header
        self.text_renderer.draw_text_over_image(
            "Amount",
            x + TransactionsConstants.DATE_COLUMN_WIDTH.value + TransactionsConstants.DESCRIPTION_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TransactionsConstants.TEXT_SECONDARY.value
        )

    def draw_transaction_row(self, transaction: dict, row_index: int, y: float):
        """Draw a single transaction row.

        Args:
            transaction: Transaction dictionary with date, description, amount
            row_index: Index of row for alternating colors
            y: Y position for the row
        """
        x = ViewConstants.CARD_X.value + TransactionsConstants.START_X_OFFSET.value
        padding = TransactionsConstants.ROW_PADDING.value

        # Row background (alternating colors)
        bg_color = TransactionsConstants.ROW_BG_EVEN.value if row_index % 2 == 0 else TransactionsConstants.ROW_BG_ODD.value
        draw_rect(
            x,
            y,
            TransactionsConstants.CONTENT_WIDTH.value,
            TransactionsConstants.ROW_HEIGHT.value,
            bg_color
        )

        # Date
        date_str = transaction.get('date', 'N/A')
        if hasattr(date_str, 'strftime'):
            date_str = date_str.strftime('%Y-%m-%d')

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            TransactionsConstants.DATE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            str(date_str),
            x + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TransactionsConstants.TEXT_SECONDARY.value
        )

        # Description
        description = transaction.get('description', transaction.get('name', 'Unknown'))

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            TransactionsConstants.CELL_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            str(description)[:40],  # Truncate long descriptions
            x + TransactionsConstants.DATE_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TransactionsConstants.TEXT_PRIMARY.value
        )

        # Amount
        amount = transaction.get('amount', 0)
        amount_color = TransactionsConstants.TEXT_POSITIVE.value if amount > 0 else TransactionsConstants.TEXT_NEGATIVE.value
        amount_str = f"${abs(amount):,.2f}"
        if amount < 0:
            amount_str = f"-{amount_str}"
        else:
            amount_str = f"+{amount_str}"

        self.text_renderer.draw_text_over_image(
            amount_str,
            x + TransactionsConstants.DATE_COLUMN_WIDTH.value + TransactionsConstants.DESCRIPTION_COLUMN_WIDTH.value + padding,
            y + padding,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            amount_color
        )

        # Bottom separator
        draw_rect(
            x,
            y + TransactionsConstants.ROW_HEIGHT.value,
            TransactionsConstants.CONTENT_WIDTH.value,
            TransactionsConstants.SEPARATOR_HEIGHT.value,
            TransactionsConstants.SEPARATOR_COLOR.value
        )

    def draw_transactions(self):
        """Draw all transaction rows."""
        start_y = ViewConstants.CARD_Y.value + TransactionsConstants.LIST_START_Y.value + TransactionsConstants.ROW_HEIGHT.value

        for idx, transaction in enumerate(self.transactions):
            row_y = start_y + (idx * TransactionsConstants.ROW_HEIGHT.value)
            self.draw_transaction_row(transaction, idx, row_y)

    def draw_back_button(self):
        """Draw the back button."""
        from helpers import draw_texture
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            TransactionsConstants.BACK_BTN_WIDTH.value,
            TransactionsConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the transactions view."""
        self.draw_back_button()
        self.draw_title()
        self.draw_header()
        self.draw_transactions()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of transactions list
        """
        return (
            TransactionsConstants.LIST_START_Y.value +
            TransactionsConstants.ROW_HEIGHT.value +  # Header
            (len(self.transactions) * TransactionsConstants.ROW_HEIGHT.value) +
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
        if (self.back_btn_x <= x <= self.back_btn_x + TransactionsConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + TransactionsConstants.BACK_BTN_HEIGHT.value):
            return TransactionsConstants.BACK_BTN_DEST.value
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
