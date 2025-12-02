from enum import Enum
from transaction_form_base import TransactionFormBase, TransactionFormBaseConstants
from dropdown import Dropdown
from textbox import TextBox
from mock_data_source import MockDataSource
from column_names import DBColumnNames, TransactionType
from planned_expense_repository import Recurrence
from view_constants import ViewConstants


class AddPlannedTransactionConstants(Enum):
    """Add Planned Transaction screen configuration constants."""

    # Title
    TITLE_TEXT = "Add Planned Transaction"

    # Section headers
    FORM_SECTION_TEXT = "Transaction Details"

    # Field widths
    FIELD_WIDTH = 250
    FIELD_SPACING = 20


class AddPlannedTransaction(TransactionFormBase):
    """Add Planned Transaction view for adding income, expenses, transfers, and refunds."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the add planned transaction view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

        # Transaction type options
        transaction_types = ["Income", "Expense", "Refund", "Transfer"]

        # Load categories from transactions
        data_source = MockDataSource()
        categories = data_source.transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist()
        categories = [c.replace("_", " ").title() for c in categories]
        categories = sorted(categories)
        categories.append("Other")

        # Recurrence options
        recurrence_options = [r.value.title() for r in Recurrence]

        # Form fields
        field_x = ViewConstants.CARD_X.value + TransactionFormBaseConstants.START_X_OFFSET.value
        self.type_dropdown = Dropdown(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, transaction_types, 0)
        self.merchant_textbox = TextBox(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, placeholder="Merchant/Description")
        self.amount_textbox = TextBox(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, placeholder="0.00")
        self.category_dropdown = Dropdown(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, categories, 0)
        self.recurrence_dropdown = Dropdown(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, recurrence_options, 0)
        self.date_textbox = TextBox(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, placeholder="YYYY-MM-DD")
        self.end_date_textbox = TextBox(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, placeholder="End date (optional)")

        # Custom category input box (for "Other")
        self.custom_category_textbox = TextBox(field_x, 0, AddPlannedTransactionConstants.FIELD_WIDTH.value, placeholder="Enter category")
        self.show_custom_category = False

    def draw_form_section(self):
        """Draw form section for adding planned transaction."""
        self.draw_section_header(
            AddPlannedTransactionConstants.FORM_SECTION_TEXT.value,
            TransactionFormBaseConstants.SECTION_HEADER_SIZE.value,
            TransactionFormBaseConstants.START_X_OFFSET.value,
            TransactionFormBaseConstants.SECTION_HEADER_COLOR.value,
            30
        )

        field_spacing = AddPlannedTransactionConstants.FIELD_SPACING.value

        # Transaction type dropdown
        self.type_dropdown.y = self.start_y
        self.type_dropdown.draw()
        self.start_y += self.type_dropdown.height + field_spacing

        # Merchant name field
        self.merchant_textbox.y = self.start_y
        self.merchant_textbox.draw()
        self.start_y += self.merchant_textbox.height + field_spacing

        # Amount field
        self.amount_textbox.y = self.start_y
        self.amount_textbox.draw()
        self.start_y += self.amount_textbox.height + field_spacing

        # Category dropdown
        self.category_dropdown.y = self.start_y
        self.category_dropdown.draw()
        self.start_y += self.category_dropdown.height + field_spacing

        # Show custom category textbox if "Other" is selected
        selected_category = self.category_dropdown.get_selected_value()
        if selected_category == "Other":
            self.show_custom_category = True
            self.custom_category_textbox.y = self.start_y
            self.custom_category_textbox.draw()
            self.start_y += self.custom_category_textbox.height + field_spacing
        else:
            self.show_custom_category = False

        # Recurrence dropdown
        self.recurrence_dropdown.y = self.start_y
        self.recurrence_dropdown.draw()
        self.start_y += self.recurrence_dropdown.height + field_spacing

        # Date field
        self.date_textbox.y = self.start_y
        self.date_textbox.draw()
        self.start_y += self.date_textbox.height + field_spacing

        # End date field
        self.end_date_textbox.y = self.start_y
        self.end_date_textbox.draw()
        self.start_y += self.end_date_textbox.height + field_spacing

        # Draw dropdown lists on top
        self.type_dropdown.draw_list()
        self.category_dropdown.draw_list()
        self.recurrence_dropdown.draw_list()

    def draw(self):
        """Draw the add planned transaction view."""
        self.start_y = TransactionFormBaseConstants.START_Y.value
        self.draw_title(
            AddPlannedTransactionConstants.TITLE_TEXT.value,
            TransactionFormBaseConstants.TITLE_SIZE.value,
            TransactionFormBaseConstants.START_X_OFFSET.value,
            TransactionFormBaseConstants.TEXT_PRIMARY.value,
            TransactionFormBaseConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_form_section()

    def handle_click(self, x: float, y: float) -> str:
        """Handle mouse clicks."""
        # Custom logging logic: Handling click
        # Handle dropdown clicks
        self.type_dropdown.handle_click(x, y)
        self.category_dropdown.handle_click(x, y)
        self.recurrence_dropdown.handle_click(x, y)

        # Handle textbox clicks
        self.merchant_textbox.handle_click(x, y)
        self.amount_textbox.handle_click(x, y)
        self.date_textbox.handle_click(x, y)
        self.end_date_textbox.handle_click(x, y)

        if self.show_custom_category:
            self.custom_category_textbox.handle_click(x, y)

        return None

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        # Custom logging logic: Handling mouse movement
        self.type_dropdown.handle_mouse_move(x, y)
        self.category_dropdown.handle_mouse_move(x, y)
        self.recurrence_dropdown.handle_mouse_move(x, y)

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        # Custom logging logic: Handling keyboard input
        # Pass key events to textboxes
        self.merchant_textbox.handle_key(key, action)
        self.amount_textbox.handle_key(key, action)
        self.date_textbox.handle_key(key, action)
        self.end_date_textbox.handle_key(key, action)

        if self.show_custom_category:
            self.custom_category_textbox.handle_key(key, action)
