from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from cash_flow import CashFlow
from mock_data_source import MockDataSource
from datetime import datetime, timedelta
import gl_wrapper as gl
import numpy as np
import pandas as pd


class DashboardConstants(Enum):
    """Dashboard screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 600

    # Title
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Dashboard"
    TITLE_BOTTOM_MARGIN = 30

    # Balance display
    BALANCE_LABEL_SIZE = 18
    BALANCE_VALUE_SIZE = 24
    BALANCE_GAP = 10
    BALANCE_BOTTOM_MARGIN = 30

    # Metrics cards
    START_Y = 40
    CARD_WIDTH = 320
    CARD_HEIGHT = 140
    CARD_GAP = 20
    CARD_RADIUS = 12
    CARDS_PER_ROW = 2

    # Card content
    CARD_PADDING = 20
    METRIC_LABEL_SIZE = 14
    METRIC_VALUE_SIZE = 36
    METRIC_LABEL_Y_OFFSET = 30
    METRIC_VALUE_Y_OFFSET = 70

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    TEXT_SECONDARY = (113, 128, 150, 255)
    TEXT_POSITIVE = (34, 139, 34, 255)  # Green for income
    TEXT_NEGATIVE = (220, 53, 69, 255)  # Red for expenses
    CARD_BG = (1, 1, 1, 1)
    CARD_BORDER = (0.9, 0.9, 0.9, 1)

    # Graph button
    GRAPH_BTN_WIDTH = 150
    GRAPH_BTN_HEIGHT = 40
    GRAPH_BTN_TEXT = "View Graph"
    GRAPH_BTN_TEXT_SIZE = 14
    GRAPH_BTN_TEXT_OFFSET_Y = 13
    GRAPH_BTN_TEXT_THICKNESS = 2
    GRAPH_BTN_TEXT_COLOR = (255, 255, 255, 255)
    GRAPH_BTN_SHADOW_COLOR = (130, 50, 30, 255)
    GRAPH_BTN_MARGIN_TOP = 40


class Dashboard:
    """Dashboard view showing cash flow metrics."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the dashboard view.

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
        self.start_y = DashboardConstants.START_Y.value
        data_source = MockDataSource()
        self.income = data_source.income
        self.expenses = data_source.expenses
        self.transfers = data_source.transfers
        self.transactions = data_source.transactions_corrected
        self.planned_income = data_source.planned_income
        self.planned_expenses = data_source.planned_expenses
        self.planned_transfers = data_source.planned_transfers
        self.cash_flow = CashFlow()
        self.metrics = self._calculate_metrics()
        self.graph_btn_bounds = None

  
    def _calculate_metrics(self) -> dict:
        """Calculate all dashboard metrics using CashFlow.

        Returns:
            Dictionary with calculated metrics
        """
        metrics = self.cash_flow.calculate_dashboard_metrics(
            self.transactions, 
            self.income,
            self.expenses,
            self.transfers
            
        )
        return metrics

    def get_data(self):
        """Get current dashboard data."""
        return self.metrics

    def update_data(self, data: dict):
        """Update dashboard with new cash flow data.

        Args:
            data: Dictionary containing cash flow metrics
        """
        self.metrics = self._calculate_metrics()

    def draw_title(self):
        """Draw the dashboard title."""
        x = ViewConstants.CARD_X.value + DashboardConstants.START_X_OFFSET.value
        y = self.start_y

        # Set font size for title
        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            DashboardConstants.TITLE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            DashboardConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            DashboardConstants.TEXT_PRIMARY.value
        )

        self.start_y += DashboardConstants.TITLE_SIZE.value + DashboardConstants.TITLE_BOTTOM_MARGIN.value

    def draw_balance(self):
        """Draw balance with label and value on same line."""
        x = ViewConstants.CARD_X.value + DashboardConstants.START_X_OFFSET.value
        y = self.start_y

        balance = self.metrics['ytd_balance']

        # Draw label
        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            DashboardConstants.BALANCE_LABEL_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            "Balance:",
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            DashboardConstants.TEXT_SECONDARY.value
        )

        # Draw value next to label
        label_width = len("Balance:") * DashboardConstants.BALANCE_LABEL_SIZE.value * 0.6
        value_x = x + label_width + DashboardConstants.BALANCE_GAP.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            DashboardConstants.BALANCE_VALUE_SIZE.value
        )

        balance_color = DashboardConstants.TEXT_POSITIVE.value if balance >= 0 else DashboardConstants.TEXT_NEGATIVE.value
        self.text_renderer.draw_text_over_image(
            f"${balance:,.2f}",
            value_x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            balance_color
        )

        self.start_y += DashboardConstants.BALANCE_VALUE_SIZE.value + DashboardConstants.BALANCE_BOTTOM_MARGIN.value

    def draw_metric_card(self, x: float, y: float, label: str, value: str, color: tuple):
        """Draw a single metric card.

        Args:
            x: X position
            y: Y position
            label: Metric label
            value: Metric value as formatted string
            color: Color tuple for the value text
        """
        # Card background
        draw_rect(
            x,
            y,
            DashboardConstants.CARD_WIDTH.value,
            DashboardConstants.CARD_HEIGHT.value,
            DashboardConstants.CARD_BG.value
        )

        # Metric label
        label_x = x + DashboardConstants.CARD_PADDING.value
        label_y = y + DashboardConstants.METRIC_LABEL_Y_OFFSET.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            DashboardConstants.METRIC_LABEL_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            label,
            label_x,
            label_y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            DashboardConstants.TEXT_SECONDARY.value
        )

        # Metric value
        value_x = x + DashboardConstants.CARD_PADDING.value
        value_y = y + DashboardConstants.METRIC_VALUE_Y_OFFSET.value

        self.text_renderer.get_font(
            ViewConstants.FONT_TYPE.value,
            DashboardConstants.METRIC_VALUE_SIZE.value
        )

        self.text_renderer.draw_text_over_image(
            value,
            value_x,
            value_y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            color
        )

    def draw_metrics(self):
        """Draw all metric cards in a grid."""
        start_x = ViewConstants.CARD_X.value + DashboardConstants.START_X_OFFSET.value
        start_y = self.start_y

        metrics = [
            ("YTD Income", f"${self.metrics['ytd_income']:,.2f}", DashboardConstants.TEXT_POSITIVE.value),
            ("YTD Expenses", f"${self.metrics['ytd_expenses']:,.2f}", DashboardConstants.TEXT_NEGATIVE.value),
            ("Income (Next 30 days)", f"${self.metrics['income_30_days']:,.2f}", DashboardConstants.TEXT_POSITIVE.value),
            ("Expenses (Next 30 days)", f"${self.metrics['expenses_30_days']:,.2f}", DashboardConstants.TEXT_NEGATIVE.value),
            ("Avg Daily Income", f"${self.metrics['avg_daily_income']:,.2f}", DashboardConstants.TEXT_POSITIVE.value),
            ("Avg Daily Expense", f"${self.metrics['avg_daily_expense']:,.2f}", DashboardConstants.TEXT_NEGATIVE.value),
        ]

        for idx, (label, value, color) in enumerate(metrics):
            row = idx // DashboardConstants.CARDS_PER_ROW.value
            col = idx % DashboardConstants.CARDS_PER_ROW.value

            x = start_x + (col * (DashboardConstants.CARD_WIDTH.value + DashboardConstants.CARD_GAP.value))
            y = start_y + (row * (DashboardConstants.CARD_HEIGHT.value + DashboardConstants.CARD_GAP.value))

            self.draw_metric_card(x, y, label, value, color)

        self.start_y = start_y + (3 * (DashboardConstants.CARD_HEIGHT.value + DashboardConstants.CARD_GAP.value))

    def draw_graph_button(self):
        """Draw the graph button."""
        self.start_y += DashboardConstants.GRAPH_BTN_MARGIN_TOP.value

        btn_x = ViewConstants.CARD_X.value + DashboardConstants.START_X_OFFSET.value
        btn_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, DashboardConstants.GRAPH_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(DashboardConstants.GRAPH_BTN_TEXT.value, DashboardConstants.GRAPH_BTN_TEXT_SIZE.value, font)
        text_x = DashboardConstants.GRAPH_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            DashboardConstants.GRAPH_BTN_WIDTH.value,
            DashboardConstants.GRAPH_BTN_HEIGHT.value,
            DashboardConstants.GRAPH_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            DashboardConstants.GRAPH_BTN_TEXT_OFFSET_Y.value,
            DashboardConstants.GRAPH_BTN_TEXT_SIZE.value,
            DashboardConstants.GRAPH_BTN_TEXT_THICKNESS.value,
            DashboardConstants.GRAPH_BTN_TEXT_COLOR.value,
            DashboardConstants.GRAPH_BTN_SHADOW_COLOR.value
        )

        self.graph_btn_bounds = (btn_x, btn_y, DashboardConstants.GRAPH_BTN_WIDTH.value, DashboardConstants.GRAPH_BTN_HEIGHT.value)

    def draw(self):
        """Draw the dashboard view."""
        self.start_y = DashboardConstants.START_Y.value
        self.draw_title()
        self.draw_balance()
        self.draw_metrics()
        self.draw_graph_button()

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        if self.graph_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.graph_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return "TIME_SERIES"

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
