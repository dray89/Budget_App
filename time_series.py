from enum import Enum
from balance_graph import BalanceGraph


class TimeSeries:
    """View showing account balance over time using BalanceGraph."""

    def __init__(self, background=None):
        """Initialize time series view."""
        self.balance_graph = BalanceGraph(background=background)

    def draw(self):
        """Draw the time series view."""
        self.balance_graph.draw()

    def get_content_height(self) -> float:
        """Calculate total content height."""
        return self.balance_graph.get_content_height()

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
        return self.balance_graph.handle_click(x, y)

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        self.balance_graph.handle_mouse_move(x, y)

    def handle_scroll(self, yoffset: float):
        """Handle scroll events."""
        self.balance_graph.handle_scroll(yoffset)

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        self.balance_graph.handle_key(key, scancode, action, mods, window)
