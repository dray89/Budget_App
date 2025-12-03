from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path
from view_constants import ViewConstants
from mock_data_source import MockDataSource
from datetime import datetime, timedelta
import gl_wrapper as gl
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io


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


class BalanceGraph:
    """View showing balance over time as a line graph."""

    def __init__(self, background=None):
        """Initialize balance graph view."""
        self.background = background
        self.text_renderer = TextRenderer()
        self.data_source = MockDataSource()
        self.start_y = BalanceGraphConstants.START_Y.value
        self.graph_texture = None
        self._generate_graph()

    def _generate_graph(self):
        """Generate balance graph as OpenGL texture."""
        # Custom logging logic: Generating balance graph

        # Get all actual transactions
        transactions = self.data_source.transactions_corrected.copy()
        transactions = transactions.sort_values('date')

        # Calculate running balance for actual transactions
        transactions['balance'] = transactions['amount'].cumsum()

        # Get current balance (last actual transaction balance)
        current_balance = transactions['balance'].iloc[-1] if not transactions.empty else 0

        # Get planned transactions
        planned_income = self.data_source.planned_income
        planned_expenses = self.data_source.planned_expenses
        planned_transfers = self.data_source.planned_transfers

        # Combine all planned transactions
        planned_all = pd.concat([planned_income, planned_expenses, planned_transfers], ignore_index=True)

        # Calculate future balance starting from current balance
        if not planned_all.empty:
            planned_all = planned_all.sort_values('date')
            planned_all['balance'] = current_balance + planned_all['amount'].cumsum()
            # Combine actual and planned for plotting
            all_transactions = pd.concat([transactions, planned_all], ignore_index=True)
        else:
            all_transactions = transactions

        # Create figure
        fig, ax = plt.subplots(figsize=(
            BalanceGraphConstants.GRAPH_WIDTH.value / BalanceGraphConstants.GRAPH_DPI.value,
            BalanceGraphConstants.GRAPH_HEIGHT.value / BalanceGraphConstants.GRAPH_DPI.value
        ), dpi=BalanceGraphConstants.GRAPH_DPI.value)

        # Plot balance line
        line_color = tuple(c/255 for c in BalanceGraphConstants.LINE_COLOR.value)
        ax.plot(all_transactions['date'], all_transactions['balance'],
                color=line_color, linewidth=2)

        # Formatting
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Balance ($)', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)

        # Tight layout
        plt.tight_layout()

        # Convert to image
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=BalanceGraphConstants.GRAPH_DPI.value,
                    bbox_inches='tight', facecolor='white')
        buf.seek(0)
        img = Image.open(buf)
        plt.close(fig)

        # Convert to OpenGL texture
        img_data = np.array(img)
        self.graph_texture = gl.load_texture_from_array(img_data)
        self.graph_width = img.width
        self.graph_height = img.height

    def draw(self):
        """Draw the balance graph view."""
        self.start_y = BalanceGraphConstants.START_Y.value

        # Draw title
        x = ViewConstants.CARD_X.value + BalanceGraphConstants.START_X_OFFSET.value
        y = self.start_y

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
            from helpers import draw_texture
            draw_texture(
                self.graph_texture,
                ViewConstants.CARD_X.value + BalanceGraphConstants.START_X_OFFSET.value,
                self.start_y,
                self.graph_width,
                self.graph_height
            )
            self.start_y += self.graph_height

    def get_content_height(self) -> float:
        """Calculate total content height."""
        return self.start_y + 50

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
