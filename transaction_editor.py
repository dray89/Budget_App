from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from data_table_view import DataTableView
from column_names import ColumnNames, DBColumnNames
from mock_data_source import MockDataSource
from datetime import datetime
import gl_wrapper as gl
import numpy as np
import pandas as pd


class CategoryEditorConstants(Enum):
    """Category Editor screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Edit Categories"
    TITLE_BOTTOM_MARGIN = 30

    # Section headers
    SECTION_HEADER_SIZE = 18
    RECATEGORIZE_SECTION_TEXT = "Recategorize Transactions"

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    SECTION_HEADER_COLOR = (21, 101, 192, 255)

    BOTTOM_PADDING = 50
    START_Y = 40


class CategoryEditor(DataTableView):
    """Category Editor view for recategorizing transactions."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the category editor view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()

        # Load all transactions from data source
        data_source = MockDataSource()
        self.transactions = data_source.transactions

        self.start_y = CategoryEditorConstants.START_Y.value

    def draw_recategorize_section(self):
        """Draw recategorize transactions section."""
        self.draw_section_header(
            CategoryEditorConstants.RECATEGORIZE_SECTION_TEXT.value,
            CategoryEditorConstants.SECTION_HEADER_SIZE.value,
            CategoryEditorConstants.START_X_OFFSET.value,
            CategoryEditorConstants.SECTION_HEADER_COLOR.value,
            30
        )

        # TODO: Add interface for recategorizing existing transactions

    def draw(self):
        """Draw the category editor view."""
        self.start_y = CategoryEditorConstants.START_Y.value
        self.draw_title(
            CategoryEditorConstants.TITLE_TEXT.value,
            CategoryEditorConstants.TITLE_SIZE.value,
            CategoryEditorConstants.START_X_OFFSET.value,
            CategoryEditorConstants.TEXT_PRIMARY.value,
            CategoryEditorConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_recategorize_section()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of category editor content
        """
        return self.start_y + CategoryEditorConstants.BOTTOM_PADDING.value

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
