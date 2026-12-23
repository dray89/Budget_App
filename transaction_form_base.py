from enum import Enum
from render_text import TextRenderer
from helpers import draw_rect, draw_button_cutout, calculate_text_width
from view_constants import ViewConstants
from transaction_editor import CategoryEditor as DataTableView
from datetime import datetime
from mock_data_source import MockDataSource
from column_names import DBColumnNames
import gl_wrapper as gl
import numpy as np
import pandas as pd


class TransactionFormBaseConstants(Enum):
    """Base constants for transaction form views."""

    # Layout positioning
    START_X_OFFSET = 60
    CONTENT_WIDTH = 640

    # Title
    TITLE_TEXT = "Planned Transactions"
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

    # Delete button
    DELETE_BTN_WIDTH = 120
    DELETE_BTN_HEIGHT = 40
    DELETE_BTN_TEXT = "Delete"
    DELETE_BTN_TEXT_SIZE = 16
    DELETE_BTN_TEXT_THICKNESS = 1
    DELETE_BTN_TEXT_COLOR = (255, 255, 255, 255)
    DELETE_BTN_SHADOW_COLOR = (220, 38, 38, 255)
    DELETE_BTN_MARGIN_TOP = 20

    # Edit button
    EDIT_BTN_WIDTH = 100
    EDIT_BTN_HEIGHT = 40
    EDIT_BTN_TEXT = "Edit"
    EDIT_BTN_TEXT_SIZE = 16
    EDIT_BTN_TEXT_THICKNESS = 1
    EDIT_BTN_TEXT_COLOR = (255, 255, 255, 255)
    EDIT_BTN_SHADOW_COLOR = (251, 146, 60, 255)

    # Add button
    ADD_BTN_WIDTH = 100
    ADD_BTN_HEIGHT = 40
    ADD_BTN_TEXT = "Add"
    ADD_BTN_TEXT_SIZE = 16
    ADD_BTN_TEXT_THICKNESS = 1
    ADD_BTN_TEXT_COLOR = (255, 255, 255, 255)
    ADD_BTN_SHADOW_COLOR = (34, 197, 94, 255)

    # Button spacing
    BTN_GAP = 15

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
        self.delete_btn_bounds = None
        self.edit_btn_bounds = None
        self.add_btn_bounds = None

        
        # Initialize transaction data dictionary
        self.transaction_data = {}

        self.load_data()
        
        # Transaction type options
        transaction_types = ["Income", "Expense", "Refund", "Transfer"]

        # Load categories from transactions
        data_source = MockDataSource()
        categories = data_source.transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist()
        categories = [c.replace("_", " ").title() for c in categories if isinstance(c, str) and c.strip()]
        categories = sorted(categories)
        categories.append("Other")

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
        x = start_x_offset
        y = self.searchbar_y
        self.start_y = y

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

    def draw_delete_button(self):
        """Draw the delete button underneath the list."""
        # Custom logging logic: Drawing delete button
        self.start_y += TransactionFormBaseConstants.DELETE_BTN_MARGIN_TOP.value
        btn_x = ViewConstants.CARD_X.value + TransactionFormBaseConstants.START_X_OFFSET.value
        btn_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransactionFormBaseConstants.DELETE_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(TransactionFormBaseConstants.DELETE_BTN_TEXT.value, TransactionFormBaseConstants.DELETE_BTN_TEXT_SIZE.value, font)
        text_x = TransactionFormBaseConstants.DELETE_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            TransactionFormBaseConstants.DELETE_BTN_WIDTH.value,
            TransactionFormBaseConstants.DELETE_BTN_HEIGHT.value,
            TransactionFormBaseConstants.DELETE_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (TransactionFormBaseConstants.DELETE_BTN_HEIGHT.value - TransactionFormBaseConstants.DELETE_BTN_TEXT_SIZE.value) // 2,
            TransactionFormBaseConstants.DELETE_BTN_TEXT_SIZE.value,
            TransactionFormBaseConstants.DELETE_BTN_TEXT_THICKNESS.value,
            TransactionFormBaseConstants.DELETE_BTN_TEXT_COLOR.value,
            TransactionFormBaseConstants.DELETE_BTN_SHADOW_COLOR.value
        )

        self.delete_btn_bounds = (btn_x, btn_y, TransactionFormBaseConstants.DELETE_BTN_WIDTH.value, TransactionFormBaseConstants.DELETE_BTN_HEIGHT.value)
        self.start_y += TransactionFormBaseConstants.DELETE_BTN_HEIGHT.value

    def draw_edit_button(self):
        """Draw edit button next to delete."""
        btn_x = ViewConstants.CARD_X.value + TransactionFormBaseConstants.START_X_OFFSET.value + TransactionFormBaseConstants.DELETE_BTN_WIDTH.value + TransactionFormBaseConstants.BTN_GAP.value
        btn_y = self.start_y - TransactionFormBaseConstants.DELETE_BTN_HEIGHT.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransactionFormBaseConstants.EDIT_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(TransactionFormBaseConstants.EDIT_BTN_TEXT.value, TransactionFormBaseConstants.EDIT_BTN_TEXT_SIZE.value, font)
        text_x = TransactionFormBaseConstants.EDIT_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            TransactionFormBaseConstants.EDIT_BTN_WIDTH.value,
            TransactionFormBaseConstants.EDIT_BTN_HEIGHT.value,
            TransactionFormBaseConstants.EDIT_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (TransactionFormBaseConstants.EDIT_BTN_HEIGHT.value - TransactionFormBaseConstants.EDIT_BTN_TEXT_SIZE.value) // 2,
            TransactionFormBaseConstants.EDIT_BTN_TEXT_SIZE.value,
            TransactionFormBaseConstants.EDIT_BTN_TEXT_THICKNESS.value,
            TransactionFormBaseConstants.EDIT_BTN_TEXT_COLOR.value,
            TransactionFormBaseConstants.EDIT_BTN_SHADOW_COLOR.value
        )

        self.edit_btn_bounds = (btn_x, btn_y, TransactionFormBaseConstants.EDIT_BTN_WIDTH.value, TransactionFormBaseConstants.EDIT_BTN_HEIGHT.value)

    def draw_add_button(self):
        """Draw add button next to edit."""
        btn_x = ViewConstants.CARD_X.value + TransactionFormBaseConstants.START_X_OFFSET.value + TransactionFormBaseConstants.DELETE_BTN_WIDTH.value + TransactionFormBaseConstants.BTN_GAP.value + TransactionFormBaseConstants.EDIT_BTN_WIDTH.value + TransactionFormBaseConstants.BTN_GAP.value
        btn_y = self.start_y - TransactionFormBaseConstants.DELETE_BTN_HEIGHT.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransactionFormBaseConstants.ADD_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(TransactionFormBaseConstants.ADD_BTN_TEXT.value, TransactionFormBaseConstants.ADD_BTN_TEXT_SIZE.value, font)
        text_x = TransactionFormBaseConstants.ADD_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            TransactionFormBaseConstants.ADD_BTN_WIDTH.value,
            TransactionFormBaseConstants.ADD_BTN_HEIGHT.value,
            TransactionFormBaseConstants.ADD_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (TransactionFormBaseConstants.ADD_BTN_HEIGHT.value - TransactionFormBaseConstants.ADD_BTN_TEXT_SIZE.value) // 2,
            TransactionFormBaseConstants.ADD_BTN_TEXT_SIZE.value,
            TransactionFormBaseConstants.ADD_BTN_TEXT_THICKNESS.value,
            TransactionFormBaseConstants.ADD_BTN_TEXT_COLOR.value,
            TransactionFormBaseConstants.ADD_BTN_SHADOW_COLOR.value
        )

        self.add_btn_bounds = (btn_x, btn_y, TransactionFormBaseConstants.ADD_BTN_WIDTH.value, TransactionFormBaseConstants.ADD_BTN_HEIGHT.value)




    @property
    def repository(self):
        data_source = MockDataSource()
        return data_source.planned_transaction_repo

    def load_data(self):
        # Load planned transactions from database
        planned_transactions = self.repository.get_all(active_only=True)
        transactions = pd.DataFrame(planned_transactions)
        self.transaction_list = []
        self.transaction_data = {}

        if transactions.empty:
            self.get_categories([])
            self.get_items([], sort_alphabetically=False, include_other=False)
            return

        width = 0 
        for index, row in transactions.iterrows():
            #ID
            transaction_id = row.get('id')
            #Merchant
            merchant = row[DBColumnNames.MERCHANT_NAME.value] if pd.notna(row.get(DBColumnNames.MERCHANT_NAME.value)) else 'N/A'
            #Date
            date_val = row.get(DBColumnNames.DATE.value)
            date_str = date_val if date_val else 'N/A'
            #Amount
            amount = abs(row[DBColumnNames.AMOUNT.value]) if pd.notna(row.get(DBColumnNames.AMOUNT.value)) else 0
            #Category
            category = row[DBColumnNames.CATEGORY_PRIMARY.value] if pd.notna(row.get(DBColumnNames.CATEGORY_PRIMARY.value)) else 'N/A'
            #Recurrence
            recurrence = row.get('recurrence', 'N/A')

            # Calculate list index before appending
            list_index = len(self.transaction_list)

            # Make display string unique by appending hidden list index using null character
            display_str = f"{merchant} | {date_str} | ${amount:,.2f} | {category} | {recurrence}\x00{list_index}"
            self.transaction_list.append(display_str)

            font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, 14)
            width_temp = calculate_text_width(display_str, 14, font)
            width = max(width, width_temp)

            # Store both display string and database ID keyed by list index
            self.transaction_data[list_index] = {
                'display': display_str,
                'db_id': transaction_id
            }

        self.max_width = width
        # Get categories and merchants from expense transactions
        if not transactions.empty:
            self.get_categories(transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist())
            self.get_items(self.transaction_list, sort_alphabetically=False, include_other=False)

    def draw(self):
        """Draw the planned transaction management view."""
        self.start_y = TransactionFormBaseConstants.START_Y.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransactionFormBaseConstants.TITLE_SIZE.value)
        title_width = calculate_text_width(TransactionFormBaseConstants.TITLE_TEXT.value, TransactionFormBaseConstants.TITLE_SIZE.value, font)

        title_x = ViewConstants.CARD_X.value/2 + title_width/2

        self.draw_title(
            TransactionFormBaseConstants.TITLE_TEXT.value,
            TransactionFormBaseConstants.TITLE_SIZE.value,
            title_x,
            TransactionFormBaseConstants.TEXT_PRIMARY.value,
            TransactionFormBaseConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_recategorize_section()
        self.draw_delete_button()
        self.draw_edit_button()
        self.draw_add_button()

    def handle_delete(self):
        """Handle delete button click - must be implemented in subclass."""
        # Custom logging logic: Delete button clicked
        pass

    def handle_edit(self):
        """Handle edit button click - must be implemented in subclass."""
        # Custom logging logic: Edit button clicked
        pass

    def handle_add(self):
        """Handle add button click - must be implemented in subclass."""
        # Custom logging logic: Add button clicked
        pass

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
        # First let parent handle CategoryEditor interactions
        result = super().handle_click(x, y)
        if result:
            return result

        # Check delete button
        if self.delete_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.delete_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.handle_delete()
                return None

        # Check edit button
        if self.edit_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.edit_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return self.handle_edit()

        # Check add button
        if self.add_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                return self.handle_add()


    def handle_delete(self):
        """Delete selected planned transactions."""
        # Custom logging logic: Deleting planned transactions
        selected_values = self.item_list.get_selected_values()

        if not selected_values:
            return

        for value in selected_values:
            if '\x00' in value:
                list_index = int(value.split('\x00')[-1])
                if list_index in self.transaction_data:
                    db_id = self.transaction_data[list_index]['db_id']
                    self.repository.delete(db_id)

        self.load_data()
        self.item_list.selected_values.clear()
        self.item_list.selected_ids.clear()

    def handle_edit(self):
        """Open selected planned transaction(s) in the editable form."""
        selected_indices = self.item_list.selected_ids
        if not selected_indices:
            return None

        selected_values = self.item_list.get_selected_values()
        selected_ids = []
        for index in selected_indices:
            if index in self.transaction_data:
                expected_display = self.transaction_data[index]['display']
                if expected_display in selected_values:
                    selected_ids.append(self.transaction_data[index]['db_id'])

        if not selected_ids:
            return None

        from bulk_transaction_entry import BulkTransactionEntry
        BulkTransactionEntry.pending_edit_ids = selected_ids
        return "BULK_TRANSACTION_ENTRY"

    def handle_add(self):
        """Navigate to bulk transaction entry view."""
        # Custom logging logic: Opening bulk transaction entry
        return "BULK_TRANSACTION_ENTRY"