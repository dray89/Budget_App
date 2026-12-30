from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path, draw_texture, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from mock_data_source import MockDataSource
from graph import Graph
from datetime import datetime, timedelta
import pandas as pd


def parse_date_flexible(date_str):
    """Parse date string in multiple formats.

    Args:
        date_str: Date string in various formats

    Returns:
        datetime object
    """
    date_str = str(date_str).strip()

    # Try ISO format first (YYYY-MM-DD)
    try:
        return datetime.fromisoformat(date_str)
    except ValueError:
        pass

    # Try MM-DD-YYYY format
    try:
        return datetime.strptime(date_str, '%m-%d-%Y')
    except ValueError:
        pass

    # Try MM/DD/YYYY format
    try:
        return datetime.strptime(date_str, '%m/%d/%Y')
    except ValueError:
        pass

    # If all fail, raise error with helpful message
    raise ValueError(f"Unable to parse date string: {date_str}. Expected YYYY-MM-DD, MM-DD-YYYY, or MM/DD/YYYY")


class BalanceGraphConstants(Enum):
    """Balance graph configuration constants."""

    # Layout
    START_X_OFFSET = 60
    START_Y = 40
    TITLE_SIZE = 32
    TITLE_TEXT = "Balance Over Time"
    TITLE_BOTTOM_MARGIN = 30

    # Graph
    GRAPH_WIDTH = 640
    GRAPH_HEIGHT = 400
    GRAPH_DPI = 100

    # Colors
    TEXT_PRIMARY = (45, 55, 72, 255)
    LINE_COLOR = (21, 101, 192)

    # Table
    DEFAULT_PROJECTION_DAYS = 14
    PROJECTION_INCREMENT_DAYS = 14
    TABLE_TITLE_SIZE = 24
    TABLE_TITLE_MARGIN = 20
    TABLE_HEADER_SIZE = 16
    TABLE_ROW_SIZE = 14
    TABLE_ROW_HEIGHT = 25
    TABLE_DATE_COL_WIDTH = 150
    TABLE_BALANCE_COL_WIDTH = 150
    TEXT_SECONDARY = (113, 128, 150, 255)

    # View More button
    VIEW_MORE_BTN_WIDTH = 150
    VIEW_MORE_BTN_HEIGHT = 40
    VIEW_MORE_BTN_TEXT = "View More"
    VIEW_MORE_BTN_TEXT_SIZE = 14
    VIEW_MORE_BTN_TEXT_OFFSET_Y = 13
    VIEW_MORE_BTN_TEXT_THICKNESS = 2
    VIEW_MORE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    VIEW_MORE_BTN_SHADOW_COLOR = (80, 80, 80, 255)
    VIEW_MORE_BTN_MARGIN_TOP = 16


class BalanceGraph:
    """View showing balance over time as a line graph."""

    def __init__(self, background=None):
        """Initialize balance graph view."""
        self.background = background
        self.text_renderer = TextRenderer()
        self.data_source = MockDataSource()
        self.start_y = BalanceGraphConstants.START_Y.value
        self.graph = Graph(
            width=BalanceGraphConstants.GRAPH_WIDTH.value,
            height=BalanceGraphConstants.GRAPH_HEIGHT.value,
            dpi=BalanceGraphConstants.GRAPH_DPI.value
        )
        self.projection_days = BalanceGraphConstants.DEFAULT_PROJECTION_DAYS.value
        self.view_more_btn_bounds = None
        self.planned_for_table = pd.DataFrame()
        self.current_balance = 0
        self.graph_texture = None
        self._generate_graph()

    def _generate_graph(self):
        """Generate balance graph as OpenGL texture."""
        # Custom logging logic: Generating balance graph

        # Get only transactions on or before today (exclude future planned rows synced into transactions)
        today_ts = pd.Timestamp(datetime.now()).normalize()
        transactions = self.data_source.transactions_corrected.copy()
        transactions['date'] = pd.to_datetime(transactions['date'])
        transactions = transactions[transactions['date'] <= today_ts].sort_values('date')

        # Calculate running balance for past/current transactions
        transactions['balance'] = transactions['amount'].cumsum()

        # Get current balance (last transaction on or before today)
        current_balance = transactions['balance'].iloc[-1] if not transactions.empty else 0

        # Get planned transactions
        planned_income = self.data_source.planned_income
        planned_expenses = self.data_source.planned_expenses
        planned_transfers = self.data_source.planned_transfers

        # Combine all planned transactions
        planned_all = pd.concat([planned_income, planned_expenses, planned_transfers], ignore_index=True)

        # Expand recurring transactions
        planned_all_expanded = self.expand_recurring_transactions(planned_all)

        # Save copy for table before filtering
        planned_for_table = planned_all_expanded.copy() if not planned_all_expanded.empty else pd.DataFrame()

        # Filter to only 3 months from today for graph
        today = datetime.now()
        three_months_out = today + timedelta(days=90)

        # Build a daily balance series so the line only drops on actual transaction dates
        # (instead of drawing a steep diagonal ramp across empty days leading up to rent)
        dates = []
        balances = []
        if not transactions.empty:
            actual_daily = transactions.groupby(transactions['date'].dt.normalize())['amount'].sum().cumsum()
            dates.extend(actual_daily.index.tolist())
            balances.extend(actual_daily.tolist())

        planned_filtered = pd.DataFrame()
        if not planned_all_expanded.empty:
            planned_all_expanded['date'] = pd.to_datetime(planned_all_expanded['date']).dt.normalize()
            planned_filtered = planned_all_expanded[
                (planned_all_expanded['date'] >= today_ts) & (planned_all_expanded['date'] <= three_months_out)
            ].sort_values('date')

        daily_changes = (
            planned_filtered.groupby('date')['amount'].sum().to_dict()
            if not planned_filtered.empty else {}
        )
        running_balance = current_balance
        end_ts = pd.Timestamp(three_months_out).normalize()
        day_cursor = today_ts
        while day_cursor <= end_ts:
            running_balance += daily_changes.get(day_cursor, 0.0)
            dates.append(day_cursor)
            balances.append(running_balance)
            day_cursor += timedelta(days=1)

        # Create graph using Graph utility
        line_color = tuple(c/255 for c in BalanceGraphConstants.LINE_COLOR.value)
        self.graph_texture = self.graph.create_line_graph(
            x_data=dates,
            y_data=balances,
            xlabel='Date',
            ylabel='Balance ($)',
            line_color=line_color
        )

        self.graph_width, self.graph_height = self.graph.get_texture_dimensions()

        # Store daily balance data for table
        self.planned_for_table = planned_for_table
        self.current_balance = current_balance
        self.daily_balances = self._calculate_daily_balances(
            transactions, self.planned_for_table, self.current_balance, self.projection_days
        )

    def _calculate_daily_balances(self, transactions, planned_all, current_balance, days=14):
        """Calculate daily balance from today for the next `days` days."""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = today + timedelta(days=days - 1)

        daily_data = []

        # Prepare planned transactions
        if not planned_all.empty:
            planned_copy = planned_all.copy()
            planned_copy['date'] = pd.to_datetime(planned_copy['date'])
        else:
            planned_copy = pd.DataFrame()

        current_day = today
        while current_day <= end_date:
            day_str = current_day.strftime('%Y-%m-%d')

            # Get all planned transactions up to and including this day
            if not planned_copy.empty:
                transactions_up_to_day = planned_copy[planned_copy['date'] <= current_day]
                day_balance = current_balance + transactions_up_to_day['amount'].sum()
            else:
                day_balance = current_balance

            daily_data.append({'date': day_str, 'balance': day_balance})
            current_day += timedelta(days=1)

        return pd.DataFrame(daily_data)

    def draw_table(self):
        """Draw daily balance table."""
        x = ViewConstants.CARD_X.value + BalanceGraphConstants.START_X_OFFSET.value
        y = self.start_y

        # Draw table title
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BalanceGraphConstants.TABLE_TITLE_SIZE.value)
        table_title = f"Daily Balance Projection (Next {self.projection_days} Days)"
        self.text_renderer.draw_text_over_image(
            table_title,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BalanceGraphConstants.TEXT_PRIMARY.value
        )
        y += BalanceGraphConstants.TABLE_TITLE_SIZE.value + BalanceGraphConstants.TABLE_TITLE_MARGIN.value

        # Draw table headers
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BalanceGraphConstants.TABLE_HEADER_SIZE.value)
        self.text_renderer.draw_text_over_image(
            "Date",
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BalanceGraphConstants.TEXT_PRIMARY.value
        )
        self.text_renderer.draw_text_over_image(
            "Balance",
            x + BalanceGraphConstants.TABLE_DATE_COL_WIDTH.value,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BalanceGraphConstants.TEXT_PRIMARY.value
        )
        y += BalanceGraphConstants.TABLE_ROW_HEIGHT.value

        # Draw table rows
        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BalanceGraphConstants.TABLE_ROW_SIZE.value)
        for _, row in self.daily_balances.iterrows():
            date_str = pd.to_datetime(row['date']).strftime('%m/%d/%Y')
            balance_str = f"${row['balance']:,.2f}"

            self.text_renderer.draw_text_over_image(
                date_str,
                x,
                y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                BalanceGraphConstants.TEXT_SECONDARY.value
            )
            self.text_renderer.draw_text_over_image(
                balance_str,
                x + BalanceGraphConstants.TABLE_DATE_COL_WIDTH.value,
                y,
                ViewConstants.WINDOW_WIDTH.value,
                ViewConstants.WINDOW_HEIGHT.value,
                BalanceGraphConstants.TEXT_SECONDARY.value
            )
            y += BalanceGraphConstants.TABLE_ROW_HEIGHT.value

        self.start_y = y

    def draw(self):
        """Draw the balance graph view."""
        self.start_y = BalanceGraphConstants.START_Y.value

        # Draw title
        x = ViewConstants.CARD_X.value + BalanceGraphConstants.START_X_OFFSET.value
        y = self.start_y + 25

        self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, BalanceGraphConstants.TITLE_SIZE.value)
        self.text_renderer.draw_text_over_image(
            BalanceGraphConstants.TITLE_TEXT.value,
            x,
            y,
            ViewConstants.WINDOW_WIDTH.value,
            ViewConstants.WINDOW_HEIGHT.value,
            BalanceGraphConstants.TEXT_PRIMARY.value
        )

        self.start_y += BalanceGraphConstants.TITLE_SIZE.value + BalanceGraphConstants.TITLE_BOTTOM_MARGIN.value

        # Draw graph
        if self.graph_texture:
            draw_texture(
                self.graph_texture,
                ViewConstants.CARD_X.value + BalanceGraphConstants.START_X_OFFSET.value,
                self.start_y,
                self.graph_width,
                self.graph_height
            )
            self.start_y += self.graph_height + 40

        # Draw daily balance table and View More button
        self.draw_table()
        self.draw_view_more_button()

    def expand_recurring_transactions(self, transactions_df):
        """Expand recurring transactions into individual occurrences based on recurrence and end_date.

        Args:
            transactions_df: DataFrame with planned transactions

        Returns:
            DataFrame with all occurrences of recurring transactions
        """
        if transactions_df.empty:
            return transactions_df

        all_occurrences = []

        for _, txn in transactions_df.iterrows():
            recurrence = txn.get('recurrence', 'once')
            start_date = parse_date_flexible(txn['date'])
            end_date_str = txn.get('end_date')

            if recurrence == 'once':
                occurrence = txn.to_dict()
                occurrence['date'] = start_date.strftime('%Y-%m-%d')
                all_occurrences.append(occurrence)
                continue

            end_date = (
                parse_date_flexible(end_date_str)
                if end_date_str
                else datetime.now() + timedelta(days=90)
            )
            current_date = start_date

            while current_date <= end_date:
                occurrence = txn.to_dict()
                occurrence['date'] = current_date.strftime('%Y-%m-%d')
                all_occurrences.append(occurrence)

                if recurrence == 'daily':
                    current_date += timedelta(days=1)
                elif recurrence == 'weekly':
                    current_date += timedelta(weeks=1)
                elif recurrence == 'monthly':
                    month = current_date.month + 1
                    year = current_date.year
                    if month > 12:
                        month = 1
                        year += 1
                    try:
                        current_date = current_date.replace(month=month, year=year)
                    except ValueError:
                        current_date = current_date.replace(month=month, year=year, day=1) + timedelta(days=30)
                        current_date = current_date.replace(day=1)
                elif recurrence == 'yearly':
                    current_date = current_date.replace(year=current_date.year + 1)
                else:
                    break

        return pd.DataFrame(all_occurrences)


    def get_content_height(self) -> float:
        """Calculate total content height including graph and table."""
        # Title + margin
        height = BalanceGraphConstants.TITLE_SIZE.value + BalanceGraphConstants.TITLE_BOTTOM_MARGIN.value

        # Graph + spacing
        if self.graph_texture:
            height += self.graph_height + 40

        # Table title + margin
        height += BalanceGraphConstants.TABLE_TITLE_SIZE.value + BalanceGraphConstants.TABLE_TITLE_MARGIN.value

        # Table header
        height += BalanceGraphConstants.TABLE_ROW_HEIGHT.value

        # Table rows (dynamic based on number of days in month)
        num_rows = len(self.daily_balances) if hasattr(self, 'daily_balances') else 0
        height += num_rows * BalanceGraphConstants.TABLE_ROW_HEIGHT.value

        # View More button + spacing
        height += (
            BalanceGraphConstants.VIEW_MORE_BTN_MARGIN_TOP.value
            + BalanceGraphConstants.VIEW_MORE_BTN_HEIGHT.value
        )

        # Bottom padding
        height += 50

        return height

    def draw_view_more_button(self):
        """Draw the cutout 'View More' button below the daily balance table."""
        if not self.background:
            self.view_more_btn_bounds = None
            return

        self.start_y += BalanceGraphConstants.VIEW_MORE_BTN_MARGIN_TOP.value
        btn_x = ViewConstants.CARD_X.value + BalanceGraphConstants.START_X_OFFSET.value
        btn_y = self.start_y

        btn_w = BalanceGraphConstants.VIEW_MORE_BTN_WIDTH.value
        btn_h = BalanceGraphConstants.VIEW_MORE_BTN_HEIGHT.value
        btn_text = BalanceGraphConstants.VIEW_MORE_BTN_TEXT.value
        text_size = BalanceGraphConstants.VIEW_MORE_BTN_TEXT_SIZE.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, text_size)
        text_width = calculate_text_width(btn_text, text_size, font)
        text_x = btn_w / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            btn_w,
            btn_h,
            btn_text,
            text_width,
            font,
            text_x,
            BalanceGraphConstants.VIEW_MORE_BTN_TEXT_OFFSET_Y.value,
            text_size,
            BalanceGraphConstants.VIEW_MORE_BTN_TEXT_THICKNESS.value,
            BalanceGraphConstants.VIEW_MORE_BTN_TEXT_COLOR.value,
            BalanceGraphConstants.VIEW_MORE_BTN_SHADOW_COLOR.value
        )

        self.view_more_btn_bounds = (btn_x, btn_y, btn_w, btn_h)
        self.start_y += btn_h

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
        if self.view_more_btn_bounds:
            btn_x, btn_y, btn_w, btn_h = self.view_more_btn_bounds
            if btn_x <= x <= btn_x + btn_w and btn_y <= y <= btn_y + btn_h:
                self.projection_days += BalanceGraphConstants.PROJECTION_INCREMENT_DAYS.value
                self.daily_balances = self._calculate_daily_balances(
                    None, self.planned_for_table, self.current_balance, self.projection_days
                )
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
