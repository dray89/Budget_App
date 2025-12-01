from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
from column_names import ColumnNames
from datetime import datetime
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

    # Back button
    BACK_BTN_X_OFFSET = 20
    BACK_BTN_Y_OFFSET = 20
    BACK_BTN_WIDTH = 80
    BACK_BTN_HEIGHT = 75
    BACK_BTN_ICON = "Assets/arrow_right.png"
    BACK_BTN_DEST = "Welcome"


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

        # Load back button
        self.back_btn_texture = gl.load_texture(
            resource_path(DashboardConstants.BACK_BTN_ICON.value),
            transpose=True
        )
        self.back_btn_x = ViewConstants.SIDEBAR_WIDTH.value + DashboardConstants.BACK_BTN_X_OFFSET.value
        self.back_btn_y = DashboardConstants.BACK_BTN_Y_OFFSET.value

    def get_data(self):
        """Get current dashboard data."""
        return self.data

    def update_data(self, data: dict):
        """Update dashboard with new cash flow data.

        Args:
            data: Dictionary containing cash flow metrics
        """
        self.data = data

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

        # Calculate YTD balance
        current_year = datetime.now().year

        ytd_income = 0
        if not self.income.empty:
            income_df = self.income.copy()
            income_df[ColumnNames.INCOME_DATE_AVAILABLE.value] = pd.to_datetime(income_df[ColumnNames.INCOME_DATE_AVAILABLE.value], errors='coerce')
            income_this_year = income_df[income_df[ColumnNames.INCOME_DATE_AVAILABLE.value].dt.year == current_year]
            ytd_income = income_this_year[ColumnNames.INCOME_AMOUNT.value].sum()

        ytd_expenses = 0
        if not self.expenses.empty:
            expenses_df = self.expenses.copy()
            expenses_df[ColumnNames.EXPENSE_DATE.value] = pd.to_datetime(expenses_df[ColumnNames.EXPENSE_DATE.value], errors='coerce')
            expenses_this_year = expenses_df[expenses_df[ColumnNames.EXPENSE_DATE.value].dt.year == current_year]
            ytd_expenses = expenses_this_year[ColumnNames.EXPENSE_AMOUNT.value].sum()

        balance = ytd_income - ytd_expenses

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

        # Calculate YTD income and expenses
        current_year = datetime.now().year
        today = datetime.now()
        thirty_days_ago = today - pd.Timedelta(days=30)

        ytd_income = 0
        income_30_days = 0
        if not self.income.empty:
            income_df = self.income.copy()
            income_df[ColumnNames.INCOME_DATE_AVAILABLE.value] = pd.to_datetime(income_df[ColumnNames.INCOME_DATE_AVAILABLE.value], errors='coerce')
            income_this_year = income_df[income_df[ColumnNames.INCOME_DATE_AVAILABLE.value].dt.year == current_year]
            ytd_income = income_this_year[ColumnNames.INCOME_AMOUNT.value].sum()

            income_last_30 = income_df[income_df[ColumnNames.INCOME_DATE_AVAILABLE.value] >= thirty_days_ago]
            income_30_days = income_last_30[ColumnNames.INCOME_AMOUNT.value].sum()

        ytd_expenses = 0
        expenses_30_days = 0
        if not self.expenses.empty:
            expenses_df = self.expenses.copy()
            expenses_df[ColumnNames.EXPENSE_DATE.value] = pd.to_datetime(expenses_df[ColumnNames.EXPENSE_DATE.value], errors='coerce')
            expenses_this_year = expenses_df[expenses_df[ColumnNames.EXPENSE_DATE.value].dt.year == current_year]
            ytd_expenses = expenses_this_year[ColumnNames.EXPENSE_AMOUNT.value].sum()

            expenses_last_30 = expenses_df[expenses_df[ColumnNames.EXPENSE_DATE.value] >= thirty_days_ago]
            expenses_30_days = expenses_last_30[ColumnNames.EXPENSE_AMOUNT.value].sum()

        balance = ytd_income - ytd_expenses
        avg_daily_income = income_30_days / 30 if income_30_days > 0 else 0
        avg_daily_expense = expenses_30_days / 30 if expenses_30_days > 0 else 0

        metrics = [
            ("YTD Income", f"${ytd_income:,.2f}", DashboardConstants.TEXT_POSITIVE.value),
            ("YTD Expenses", f"${ytd_expenses:,.2f}", DashboardConstants.TEXT_NEGATIVE.value),
            ("Income (30 days)", f"${income_30_days:,.2f}", DashboardConstants.TEXT_POSITIVE.value),
            ("Expenses (30 days)", f"${expenses_30_days:,.2f}", DashboardConstants.TEXT_NEGATIVE.value),
            ("Avg Daily Income", f"${avg_daily_income:,.2f}", DashboardConstants.TEXT_POSITIVE.value),
            ("Avg Daily Expense", f"${avg_daily_expense:,.2f}", DashboardConstants.TEXT_NEGATIVE.value),
        ]

        for idx, (label, value, color) in enumerate(metrics):
            row = idx // DashboardConstants.CARDS_PER_ROW.value
            col = idx % DashboardConstants.CARDS_PER_ROW.value

            x = start_x + (col * (DashboardConstants.CARD_WIDTH.value + DashboardConstants.CARD_GAP.value))
            y = start_y + (row * (DashboardConstants.CARD_HEIGHT.value + DashboardConstants.CARD_GAP.value))

            self.draw_metric_card(x, y, label, value, color)

    def draw_back_button(self):
        """Draw the back button."""
        from helpers import draw_texture
        draw_texture(
            self.back_btn_texture[0],
            self.back_btn_x,
            self.back_btn_y,
            DashboardConstants.BACK_BTN_WIDTH.value,
            DashboardConstants.BACK_BTN_HEIGHT.value
        )

    def draw(self):
        """Draw the dashboard view."""
        self.start_y = DashboardConstants.START_Y.value
        self.draw_back_button()
        self.draw_title()
        self.draw_balance()
        self.draw_metrics()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of dashboard content
        """
        num_metrics = 8  # Number of metric cards
        num_rows = (num_metrics + DashboardConstants.CARDS_PER_ROW.value - 1) // DashboardConstants.CARDS_PER_ROW.value
        return (
            DashboardConstants.CARDS_START_Y.value +
            (num_rows * DashboardConstants.CARD_HEIGHT.value) +
            ((num_rows - 1) * DashboardConstants.CARD_GAP.value) +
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
        if (self.back_btn_x <= x <= self.back_btn_x + DashboardConstants.BACK_BTN_WIDTH.value and
            self.back_btn_y <= y <= self.back_btn_y + DashboardConstants.BACK_BTN_HEIGHT.value):
            return DashboardConstants.BACK_BTN_DEST.value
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
