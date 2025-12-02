from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, resource_path, draw_button_cutout, calculate_text_width, draw_texture
from view_constants import ViewConstants
from data_table_view import DataTableView
from column_names import ColumnNames
from mock_data_source import MockDataSource
import gl_wrapper as gl
import numpy as np
import pandas as pd
from datetime import datetime


class TransfersConstants(Enum):
    """Transfers screen configuration constants."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_SIZE = 32
    TITLE_THICKNESS = 1
    TITLE_LETTER_SPACING = 1
    TITLE_TEXT = "Transfers"
    TITLE_BOTTOM_MARGIN = 30

    # Section headers
    SECTION_HEADER_SIZE = 18
    TRANSFER_IN_SECTION_TEXT = "Transfers In"
    TRANSFER_OUT_SECTION_TEXT = "Transfers Out"
    PLANNED_TRANSFERS_SECTION_TEXT = "Planned Transfers"

    # Transaction list
    LIST_START_OFFSET = 40
    ROW_HEIGHT = 60
    ROW_PADDING_X = 15
    ROW_PADDING_Y = 15
    SEPARATOR_HEIGHT = 1
    SECTION_SPACING = 60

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
    TEXT_TRANSFER_IN = (34, 139, 34, 255)  # Green for transfers in
    TEXT_TRANSFER_OUT = (220, 53, 69, 255)  # Red for transfers out
    ROW_BG_EVEN = (0.98, 0.98, 0.98, 1)
    ROW_BG_ODD = (1, 1, 1, 1)
    SEPARATOR_COLOR = (0.9, 0.9, 0.9, 1)
    HEADER_BG = (0.95, 0.95, 0.95, 1)
    SECTION_HEADER_COLOR = (21, 101, 192, 255)  # Blue accent

    # Display limits
    INITIAL_TRANSFER_IN_ROWS = 5
    INITIAL_TRANSFER_OUT_ROWS = 5
    INITIAL_PLANNED_ROWS = 3
    ROWS_PER_LOAD = 5

    # Load More button
    LOAD_MORE_BTN_HEIGHT = 40
    LOAD_MORE_BTN_WIDTH = 100
    LOAD_MORE_BTN_MARGIN_TOP = 20
    LOAD_MORE_BTN_MARGIN_BOTTOM = 20
    LOAD_MORE_BTN_TEXT = "Load More"
    LOAD_MORE_BTN_TEXT_SIZE = 14
    LOAD_MORE_BTN_TEXT_OFFSET_X = 32
    LOAD_MORE_BTN_TEXT_OFFSET_Y = 13
    LOAD_MORE_BTN_TEXT_THICKNESS = 2
    LOAD_MORE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    LOAD_MORE_BTN_SHADOW_COLOR = (80, 80, 80, 255)

    # Action buttons
    ACTION_BTN_HEIGHT = 40
    ACTION_BTN_WIDTH = 150
    ACTION_BTN_SPACING = 20
    ACTION_BTN_MARGIN_TOP = 40
    EDIT_CATEGORIES_BTN_TEXT = "Edit Categories"
    ADD_PLANNED_BTN_TEXT = "Add Planned Transfer"
    ACTION_BTN_TEXT_SIZE = 14
    ACTION_BTN_TEXT_OFFSET_Y = 13
    ACTION_BTN_TEXT_THICKNESS = 2
    ACTION_BTN_TEXT_COLOR = (255, 255, 255, 255)
    ACTION_BTN_SHADOW_COLOR = (80, 80, 80, 255)

    BOTTOM_PADDING = 50
    START_Y = 40


class Transfers(DataTableView):
    """Transfers view showing transfers in and out."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the transfers view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.today = datetime.now()

        # Load transfers data from data source
        data_source = MockDataSource()
        transfers = data_source.transfers

        # Split into TRANSFER_IN (positive) and TRANSFER_OUT (negative) and rename columns
        if not transfers.empty:
            # TRANSFER_IN (positive amounts)
            transfers_in_df = transfers[transfers['amount'] > 0].copy()
            if not transfers_in_df.empty:
                self.transfers_in = transfers_in_df.rename(columns={
                    'date': ColumnNames.INCOME_DATE_AVAILABLE.value,
                    'amount': ColumnNames.INCOME_AMOUNT.value,
                    'merchant_name': ColumnNames.INCOME_NAME.value
                })
                self.transfers_in[ColumnNames.INCOME_DESCRIPTION.value] = self.transfers_in[ColumnNames.INCOME_NAME.value]
            else:
                self.transfers_in = pd.DataFrame()

            # TRANSFER_OUT (negative amounts - keep as negative)
            transfers_out_df = transfers[transfers['amount'] < 0].copy()
            if not transfers_out_df.empty:
                self.transfers_out = transfers_out_df.rename(columns={
                    'date': ColumnNames.EXPENSE_DATE.value,
                    'amount': ColumnNames.EXPENSE_AMOUNT.value,
                    'merchant_name': ColumnNames.EXPENSE_NAME.value
                })
                self.transfers_out[ColumnNames.EXPENSE_DESCRIPTION.value] = self.transfers_out[ColumnNames.EXPENSE_NAME.value]
            else:
                self.transfers_out = pd.DataFrame()
        else:
            self.transfers_in = pd.DataFrame()
            self.transfers_out = pd.DataFrame()

        self.start_y = TransfersConstants.START_Y.value

        # Track how many rows to display
        self.transfer_in_rows_to_show = TransfersConstants.INITIAL_TRANSFER_IN_ROWS.value
        self.transfer_out_rows_to_show = TransfersConstants.INITIAL_TRANSFER_OUT_ROWS.value
        self.planned_rows_to_show = TransfersConstants.INITIAL_PLANNED_ROWS.value

        # Track button positions for click handling
        self.transfer_in_load_more_btn_bounds = None
        self.transfer_out_load_more_btn_bounds = None
        self.planned_load_more_btn_bounds = None
        self.transfer_in_edit_btn_bounds = None
        self.transfer_out_edit_btn_bounds = None
        self.add_planned_btn_bounds = None

    def get_data(self):
        """Get current transfers data."""
        return {
            'transfers_in': self.transfers_in,
            'transfers_out': self.transfers_out
        }


    def draw_transfer_rows(self, transfers_to_show, date_col, desc_col, name_col, amount_col, amount_color):
        """Draw transfer rows using base class draw_data_rows."""
        x = ViewConstants.CARD_X.value + TransfersConstants.START_X_OFFSET.value
        pad_x = TransfersConstants.ROW_PADDING_X.value
        pad_y = TransfersConstants.ROW_PADDING_Y.value

        date_x = x + pad_x
        desc_x = x + TransfersConstants.DATE_COLUMN_WIDTH.value + pad_x
        amount_x = x + TransfersConstants.DATE_COLUMN_WIDTH.value + TransfersConstants.DESCRIPTION_COLUMN_WIDTH.value + pad_x

        self.draw_data_rows(
            transfers_to_show,
            date_col,
            desc_col,
            name_col,
            amount_col,
            x,
            TransfersConstants.CONTENT_WIDTH.value,
            TransfersConstants.ROW_HEIGHT.value,
            TransfersConstants.ROW_BG_EVEN.value,
            TransfersConstants.ROW_BG_ODD.value,
            date_x,
            TransfersConstants.DATE_SIZE.value,
            TransfersConstants.TEXT_SECONDARY.value,
            desc_x,
            TransfersConstants.CELL_SIZE.value,
            TransfersConstants.TEXT_PRIMARY.value,
            amount_x,
            amount_color
        )


    def draw_transfers_in(self):
        """Draw transfers in section."""
        self.draw_section_header(
            TransfersConstants.TRANSFER_IN_SECTION_TEXT.value,
            TransfersConstants.SECTION_HEADER_SIZE.value,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.SECTION_HEADER_COLOR.value,
            TransfersConstants.LIST_START_OFFSET.value
        )

        total_rows = len(self.transfers_in)
        transfers_to_show = self.transfers_in.head(self.transfer_in_rows_to_show)

        if not transfers_to_show.empty:
            self.draw_transfer_rows(
                transfers_to_show,
                ColumnNames.INCOME_DATE_AVAILABLE.value,
                ColumnNames.INCOME_DESCRIPTION.value,
                ColumnNames.INCOME_NAME.value,
                ColumnNames.INCOME_AMOUNT.value,
                TransfersConstants.TEXT_TRANSFER_IN.value
            )
            self.start_y += len(transfers_to_show) * TransfersConstants.ROW_HEIGHT.value

        # Draw Load More button if there are more rows
        has_more = total_rows > self.transfer_in_rows_to_show
        self.transfer_in_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.LOAD_MORE_BTN_WIDTH.value,
            TransfersConstants.LOAD_MORE_BTN_HEIGHT.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            TransfersConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            TransfersConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            TransfersConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Edit Categories button next to Load More button
        self.transfer_in_edit_btn_bounds = self.draw_edit_categories_button(self.transfer_in_load_more_btn_bounds)

        self.start_y += TransfersConstants.SECTION_SPACING.value

    def draw_transfers_out(self):
        """Draw transfers out section."""
        self.draw_section_header(
            TransfersConstants.TRANSFER_OUT_SECTION_TEXT.value,
            TransfersConstants.SECTION_HEADER_SIZE.value,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.SECTION_HEADER_COLOR.value,
            TransfersConstants.LIST_START_OFFSET.value
        )

        total_rows = len(self.transfers_out)
        transfers_to_show = self.transfers_out.head(self.transfer_out_rows_to_show)

        if not transfers_to_show.empty:
            self.draw_transfer_rows(
                transfers_to_show,
                ColumnNames.EXPENSE_DATE.value,
                ColumnNames.EXPENSE_DESCRIPTION.value,
                ColumnNames.EXPENSE_NAME.value,
                ColumnNames.EXPENSE_AMOUNT.value,
                TransfersConstants.TEXT_TRANSFER_OUT.value
            )
            self.start_y += len(transfers_to_show) * TransfersConstants.ROW_HEIGHT.value

        # Draw Load More button if there are more rows
        has_more = total_rows > self.transfer_out_rows_to_show
        self.transfer_out_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.LOAD_MORE_BTN_WIDTH.value,
            TransfersConstants.LOAD_MORE_BTN_HEIGHT.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            TransfersConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            TransfersConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            TransfersConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Edit Categories button next to Load More button
        self.transfer_out_edit_btn_bounds = self.draw_edit_categories_button(self.transfer_out_load_more_btn_bounds)


    def draw_planned_transfers(self):
        """Draw planned transfers section."""
        self.draw_section_header(
            TransfersConstants.PLANNED_TRANSFERS_SECTION_TEXT.value,
            TransfersConstants.SECTION_HEADER_SIZE.value,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.SECTION_HEADER_COLOR.value,
            TransfersConstants.LIST_START_OFFSET.value
        )

        # TODO: Load and display planned transfers when implemented
        # For now, just draw empty section
        total_rows = 0
        has_more = total_rows > self.planned_rows_to_show
        self.planned_load_more_btn_bounds = self.draw_load_more_button(
            has_more,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.LOAD_MORE_BTN_WIDTH.value,
            TransfersConstants.LOAD_MORE_BTN_HEIGHT.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_SIZE.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_OFFSET_Y.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_THICKNESS.value,
            TransfersConstants.LOAD_MORE_BTN_TEXT_COLOR.value,
            TransfersConstants.LOAD_MORE_BTN_SHADOW_COLOR.value,
            TransfersConstants.LOAD_MORE_BTN_MARGIN_TOP.value,
            TransfersConstants.LOAD_MORE_BTN_MARGIN_BOTTOM.value
        )

        # Draw Add Planned Transfer button next to Load More button
        self.draw_add_planned_button(self.planned_load_more_btn_bounds)

    def draw_edit_categories_button(self, load_more_btn_bounds):
        """Draw Edit Categories button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None

        Returns:
            Tuple of (x, y, width, height) for the button bounds
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + TransfersConstants.ACTION_BTN_SPACING.value
        else:
            # No load more button, position below section with margin
            self.start_y += TransfersConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + TransfersConstants.START_X_OFFSET.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransfersConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(TransfersConstants.EDIT_CATEGORIES_BTN_TEXT.value, TransfersConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = TransfersConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            self.start_y,
            TransfersConstants.ACTION_BTN_WIDTH.value,
            TransfersConstants.ACTION_BTN_HEIGHT.value,
            TransfersConstants.EDIT_CATEGORIES_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            TransfersConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            TransfersConstants.ACTION_BTN_TEXT_SIZE.value,
            TransfersConstants.ACTION_BTN_TEXT_THICKNESS.value,
            TransfersConstants.ACTION_BTN_TEXT_COLOR.value,
            TransfersConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        btn_bounds = (x, self.start_y, TransfersConstants.ACTION_BTN_WIDTH.value, TransfersConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += TransfersConstants.ACTION_BTN_HEIGHT.value

        return btn_bounds

    def draw_add_planned_button(self, load_more_btn_bounds):
        """Draw Add Planned Transfer button next to load more button.

        Args:
            load_more_btn_bounds: Tuple of (x, y, width, height) from load more button, or None
        """
        if load_more_btn_bounds:
            # Position next to load more button
            load_x, load_y, load_width, load_height = load_more_btn_bounds
            x = load_x + load_width + TransfersConstants.ACTION_BTN_SPACING.value
            y = load_y
        else:
            # No load more button, position below section with margin
            self.start_y += TransfersConstants.ACTION_BTN_MARGIN_TOP.value
            x = ViewConstants.CARD_X.value + TransfersConstants.START_X_OFFSET.value
            y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransfersConstants.ACTION_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(TransfersConstants.ADD_PLANNED_BTN_TEXT.value, TransfersConstants.ACTION_BTN_TEXT_SIZE.value, font)
        text_x = TransfersConstants.ACTION_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            x,
            y,
            TransfersConstants.ACTION_BTN_WIDTH.value,
            TransfersConstants.ACTION_BTN_HEIGHT.value,
            TransfersConstants.ADD_PLANNED_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            TransfersConstants.ACTION_BTN_TEXT_OFFSET_Y.value,
            TransfersConstants.ACTION_BTN_TEXT_SIZE.value,
            TransfersConstants.ACTION_BTN_TEXT_THICKNESS.value,
            TransfersConstants.ACTION_BTN_TEXT_COLOR.value,
            TransfersConstants.ACTION_BTN_SHADOW_COLOR.value
        )

        self.add_planned_btn_bounds = (x, y, TransfersConstants.ACTION_BTN_WIDTH.value, TransfersConstants.ACTION_BTN_HEIGHT.value)

        # Only update start_y if there was no load more button (we created our own margin)
        if not load_more_btn_bounds:
            self.start_y += TransfersConstants.ACTION_BTN_HEIGHT.value

    def draw(self):
        """Draw the transfers view."""
        self.start_y = TransfersConstants.START_Y.value
        self.draw_title(
            TransfersConstants.TITLE_TEXT.value,
            TransfersConstants.TITLE_SIZE.value,
            TransfersConstants.START_X_OFFSET.value,
            TransfersConstants.TEXT_PRIMARY.value,
            TransfersConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_transfers_in()
        self.draw_transfers_out()
        self.draw_planned_transfers()

    def get_content_height(self) -> float:
        """Calculate total content height for scrolling.

        Returns:
            Total height of transfers content
        """
        return self.start_y + TransfersConstants.BOTTOM_PADDING.value

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks.

        Args:
            x: Mouse X position
            y: Mouse Y position

        Returns:
            View name to switch to, or None
        """
        # Check Edit Categories buttons (transfers in)
        if self.transfer_in_edit_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.transfer_in_edit_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return "TRANSACTION_EDITOR"

        # Check Edit Categories buttons (transfers out)
        if self.transfer_out_edit_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.transfer_out_edit_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return "TRANSACTION_EDITOR"

        # Check Add Planned Transfer button
        if self.add_planned_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_planned_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return "ADD_PLANNED_TRANSFER"

        # Check transfers in Load More button
        if self.transfer_in_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.transfer_in_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.transfer_in_rows_to_show += TransfersConstants.ROWS_PER_LOAD.value
                return None

        # Check transfers out Load More button
        if self.transfer_out_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.transfer_out_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.transfer_out_rows_to_show += TransfersConstants.ROWS_PER_LOAD.value
                return None

        # Check planned transfers Load More button
        if self.planned_load_more_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.planned_load_more_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.planned_rows_to_show += TransfersConstants.ROWS_PER_LOAD.value
                return None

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
