from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from transaction_editor import CategoryEditor as DataTableView
from datetime import datetime
import gl_wrapper as gl
import numpy as np
import pandas as pd


class TransactionFormBaseConstants(Enum):
    """Base constants for transaction form views."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_BOTTOM_MARGIN = 30

    # Section headers
    SECTION_HEADER_SIZE = 18

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    SECTION_HEADER_COLOR = (21, 101, 192, 255)

    BOTTOM_PADDING = 50
    START_Y = 40


class TransactionFormBase(DataTableView):
    """Base class for transaction form views (add planned income/expense/transfer)."""

    def __init__(self, background=None):
        """Initialize the transaction form base view.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()
        self.start_y = TransactionFormBaseConstants.START_Y.value

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of form content
        """
        return self.start_y + TransactionFormBaseConstants.BOTTOM_PADDING.value

    def draw_section_header(self, text, size, start_x_offset, color, bottom_margin):
        """Draw a section header.

        Args:
            text: Text to display
            size: Font size
            start_x_offset: X offset from card edge
            color: RGBA color tuple
            bottom_margin: Margin below header
        """
        x = ViewConstants.CARD_X.value + start_x_offset
        y = self.start_y

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, size)
        self.text_renderer.draw_text_over_image(
            text,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            color
        )

        self.start_y += size + bottom_margin

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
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
