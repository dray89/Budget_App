from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_texture
from view_constants import ViewConstants
from mock_data_source import MockDataSource
from graph import Graph
from datetime import datetime
import pandas as pd


class TimeSeriesConstants(Enum):
    """Time series view configuration constants."""

    START_X_OFFSET = 60
    START_Y = 40
    TITLE_SIZE = 32
    TITLE_TEXT = "Balance Over Time"
    TITLE_BOTTOM_MARGIN = 30
    BOTTOM_PADDING = 50

    TEXT_PRIMARY = (45, 55, 72, 255)
    LINE_COLOR = (0.082, 0.396, 0.753)


class TimeSeries:
    """View showing account balance over time."""

    def __init__(self, background=None):
        """Initialize time series view."""
        self.background = background
        self.text_renderer = TextRenderer()
        self.data_source = MockDataSource()
        self.start_y = TimeSeriesConstants.START_Y.value
        self.graph = Graph()
        self.graph_texture = None
        self._generate_graph()

    def _generate_graph(self):
        """Generate balance line graph."""
        # Custom logging logic: Generating balance graph
        transactions = self.data_source.transactions_corrected.copy()
        transactions = transactions.sort_values('date')

        transactions['balance'] = transactions['amount'].cumsum()

        dates = transactions['date'].tolist()
        balances = transactions['balance'].tolist()

        self.graph_texture = self.graph.create_line_graph(
            x_data=dates,
            y_data=balances,
            xlabel='Date',
            ylabel='Balance ($)',
            line_color=TimeSeriesConstants.LINE_COLOR.value
        )

    def draw(self):
        """Draw the time series view."""
        self.start_y = TimeSeriesConstants.START_Y.value

        x = ViewConstants.CARD_X.value + TimeSeriesConstants.START_X_OFFSET.value
        y = self.start_y

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TimeSeriesConstants.TITLE_SIZE.value)
        self.text_renderer.draw_text_over_image(
            TimeSeriesConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            TimeSeriesConstants.TEXT_PRIMARY.value
        )

        self.start_y += TimeSeriesConstants.TITLE_SIZE.value + TimeSeriesConstants.TITLE_BOTTOM_MARGIN.value

        if self.graph_texture:
            width, height = self.graph.get_texture_dimensions()
            draw_texture(
                self.graph_texture,
                ViewConstants.CARD_X.value + TimeSeriesConstants.START_X_OFFSET.value,
                self.start_y,
                width,
                height
            )
            self.start_y += height

    def get_content_height(self) -> float:
        """Calculate total content height."""
        return self.start_y + TimeSeriesConstants.BOTTOM_PADDING.value

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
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
