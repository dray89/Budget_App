from enum import Enum
from transaction_form_base import TransactionFormBase, TransactionFormBaseConstants
from transaction_editor import CategoryEditor
from dropdown import Dropdown
from textbox import TextBox
from mock_data_source import MockDataSource
from column_names import DBColumnNames, TransactionType
from planned_transaction_repository import Recurrence
from view_constants import ViewConstants
from helpers import draw_button_cutout, calculate_text_width
import pandas as pd


class AddPlannedTransactionConstants(Enum):
    """Add Planned Transaction screen configuration constants."""

    # Title
    TITLE_TEXT = "Planned Transactions"

    # Section headers
    FORM_SECTION_TEXT = "Add Transaction"

    # Field widths
    FIELD_WIDTH = 250
    FIELD_SPACING = 20

    # Submit button
    SUBMIT_BTN_WIDTH = 120
    SUBMIT_BTN_HEIGHT = 40
    SUBMIT_BTN_TEXT = "Submit"
    SUBMIT_BTN_TEXT_SIZE = 16
    SUBMIT_BTN_TEXT_OFFSET_Y = 13
    SUBMIT_BTN_TEXT_THICKNESS = 1
    SUBMIT_BTN_TEXT_COLOR = (255, 255, 255, 255)
    SUBMIT_BTN_SHADOW_COLOR = (49, 126, 241, 255)
    SUBMIT_BTN_MARGIN_TOP = 30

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


class AddPlannedTransaction(TransactionFormBase):
    """Add Planned Transaction view for adding income, expenses, transfers, and refunds."""

    def __init__(self, background=None):
        """Initialize the add planned transaction view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

        # Initialize transaction data dictionary
        self.transaction_data = {}

        self.load_data()
        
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

        # Submit button bounds
        self.submit_btn_bounds = None

        # Edit and Add button bounds
        self.edit_btn_bounds = None
        self.add_btn_bounds = None

        # Database repository

        self.show_merchants = False
        self.title = "Planned Transactions"
        
   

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



    def draw_edit_button(self):
        """Draw edit button next to delete."""
        btn_x = ViewConstants.CARD_X.value + TransactionFormBaseConstants.START_X_OFFSET.value + TransactionFormBaseConstants.DELETE_BTN_WIDTH.value + AddPlannedTransactionConstants.BTN_GAP.value
        btn_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, AddPlannedTransactionConstants.EDIT_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(AddPlannedTransactionConstants.EDIT_BTN_TEXT.value, AddPlannedTransactionConstants.EDIT_BTN_TEXT_SIZE.value, font)
        text_x = AddPlannedTransactionConstants.EDIT_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            AddPlannedTransactionConstants.EDIT_BTN_WIDTH.value,
            AddPlannedTransactionConstants.EDIT_BTN_HEIGHT.value,
            AddPlannedTransactionConstants.EDIT_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (AddPlannedTransactionConstants.EDIT_BTN_HEIGHT.value - AddPlannedTransactionConstants.EDIT_BTN_TEXT_SIZE.value) // 2,
            AddPlannedTransactionConstants.EDIT_BTN_TEXT_SIZE.value,
            AddPlannedTransactionConstants.EDIT_BTN_TEXT_THICKNESS.value,
            AddPlannedTransactionConstants.EDIT_BTN_TEXT_COLOR.value,
            AddPlannedTransactionConstants.EDIT_BTN_SHADOW_COLOR.value
        )

        self.edit_btn_bounds = (btn_x, btn_y, AddPlannedTransactionConstants.EDIT_BTN_WIDTH.value, AddPlannedTransactionConstants.EDIT_BTN_HEIGHT.value)

    def draw_add_button(self):
        """Draw add button next to edit."""
        btn_x = ViewConstants.CARD_X.value + TransactionFormBaseConstants.START_X_OFFSET.value + TransactionFormBaseConstants.DELETE_BTN_WIDTH.value + AddPlannedTransactionConstants.BTN_GAP.value + AddPlannedTransactionConstants.EDIT_BTN_WIDTH.value + AddPlannedTransactionConstants.BTN_GAP.value
        btn_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, AddPlannedTransactionConstants.ADD_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(AddPlannedTransactionConstants.ADD_BTN_TEXT.value, AddPlannedTransactionConstants.ADD_BTN_TEXT_SIZE.value, font)
        text_x = AddPlannedTransactionConstants.ADD_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            AddPlannedTransactionConstants.ADD_BTN_WIDTH.value,
            AddPlannedTransactionConstants.ADD_BTN_HEIGHT.value,
            AddPlannedTransactionConstants.ADD_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            (AddPlannedTransactionConstants.ADD_BTN_HEIGHT.value - AddPlannedTransactionConstants.ADD_BTN_TEXT_SIZE.value) // 2,
            AddPlannedTransactionConstants.ADD_BTN_TEXT_SIZE.value,
            AddPlannedTransactionConstants.ADD_BTN_TEXT_THICKNESS.value,
            AddPlannedTransactionConstants.ADD_BTN_TEXT_COLOR.value,
            AddPlannedTransactionConstants.ADD_BTN_SHADOW_COLOR.value
        )

        self.add_btn_bounds = (btn_x, btn_y, AddPlannedTransactionConstants.ADD_BTN_WIDTH.value, AddPlannedTransactionConstants.ADD_BTN_HEIGHT.value)

    def draw_form_section(self):
        """Draw form section for adding planned transaction."""
        x = self.dropdown_x + self.max_width + 25
        self.draw_section_header(
            AddPlannedTransactionConstants.FORM_SECTION_TEXT.value,
            TransactionFormBaseConstants.SECTION_HEADER_SIZE.value,
            x,
            TransactionFormBaseConstants.SECTION_HEADER_COLOR.value,
            20
        )

        field_spacing = AddPlannedTransactionConstants.FIELD_SPACING.value

        # Transaction type dropdown
        self.type_dropdown.x = x
        self.type_dropdown.y = self.start_y
        self.type_dropdown.draw()
        self.start_y += self.type_dropdown.height + field_spacing

        # Merchant name field
        self.merchant_textbox.x = x
        self.merchant_textbox.y = self.start_y
        self.merchant_textbox.draw()
        self.start_y += self.merchant_textbox.height + field_spacing

        # Amount field
        self.amount_textbox.x = x
        self.amount_textbox.y = self.start_y
        self.amount_textbox.draw()
        self.start_y += self.amount_textbox.height + field_spacing

        # Category dropdown
        self.category_dropdown.x = x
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
        self.recurrence_dropdown.x = x
        self.recurrence_dropdown.y = self.start_y
        self.recurrence_dropdown.draw()
        self.start_y += self.recurrence_dropdown.height + field_spacing

        # Date field
        self.date_textbox.x = x
        self.date_textbox.y = self.start_y
        self.date_textbox.draw()
        self.start_y += self.date_textbox.height + field_spacing

        # End date field
        self.end_date_textbox.x  = x
        self.end_date_textbox.y = self.start_y
        self.end_date_textbox.draw()
        self.start_y += self.end_date_textbox.height + field_spacing

        # Submit button
        self.start_y += AddPlannedTransactionConstants.SUBMIT_BTN_MARGIN_TOP.value
        self.draw_submit_button(x)

        # Draw dropdown lists on top
        self.type_dropdown.draw_list()
        self.category_dropdown.draw_list()
        self.recurrence_dropdown.draw_list()

    def draw_submit_button(self, btn_x):
        """Draw the submit button."""

        btn_y = self.start_y

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, AddPlannedTransactionConstants.SUBMIT_BTN_TEXT_SIZE.value)
        text_width = calculate_text_width(AddPlannedTransactionConstants.SUBMIT_BTN_TEXT.value, AddPlannedTransactionConstants.SUBMIT_BTN_TEXT_SIZE.value, font)
        text_x = AddPlannedTransactionConstants.SUBMIT_BTN_WIDTH.value / 2 - text_width / 2

        draw_button_cutout(
            self.text_renderer,
            self.background.texture_id,
            btn_x,
            btn_y,
            AddPlannedTransactionConstants.SUBMIT_BTN_WIDTH.value,
            AddPlannedTransactionConstants.SUBMIT_BTN_HEIGHT.value,
            AddPlannedTransactionConstants.SUBMIT_BTN_TEXT.value,
            text_width,
            font,
            text_x,
            AddPlannedTransactionConstants.SUBMIT_BTN_TEXT_OFFSET_Y.value,
            AddPlannedTransactionConstants.SUBMIT_BTN_TEXT_SIZE.value,
            AddPlannedTransactionConstants.SUBMIT_BTN_TEXT_THICKNESS.value,
            AddPlannedTransactionConstants.SUBMIT_BTN_TEXT_COLOR.value,
            AddPlannedTransactionConstants.SUBMIT_BTN_SHADOW_COLOR.value
        )

        self.submit_btn_bounds = (btn_x, btn_y, AddPlannedTransactionConstants.SUBMIT_BTN_WIDTH.value, AddPlannedTransactionConstants.SUBMIT_BTN_HEIGHT.value)
        self.start_y += AddPlannedTransactionConstants.SUBMIT_BTN_HEIGHT.value

    def draw(self):
        """Draw the add planned transaction view."""
        self.start_y = TransactionFormBaseConstants.START_Y.value

        font = self.text_renderer.get_font(ViewConstants.FONT_TYPE.value, TransactionFormBaseConstants.TITLE_SIZE.value)
        title_width = calculate_text_width(AddPlannedTransactionConstants.TITLE_TEXT.value, TransactionFormBaseConstants.TITLE_SIZE.value, font)

        title_x = ViewConstants.CARD_X.value/2 + title_width/2

        self.draw_title(
            AddPlannedTransactionConstants.TITLE_TEXT.value,
            TransactionFormBaseConstants.TITLE_SIZE.value,
            title_x,
            TransactionFormBaseConstants.TEXT_PRIMARY.value,
            TransactionFormBaseConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_recategorize_section()
        self.draw_delete_button()
        self.draw_edit_button()
        self.draw_add_button()
        self.draw_form_section()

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
                self.handle_edit()
                return None

        # Check add button
        if self.add_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.add_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self.handle_add()
                return None

        # Check form submit button
        if self.submit_btn_bounds:
            btn_x, btn_y, btn_width, btn_height = self.submit_btn_bounds
            if (btn_x <= x <= btn_x + btn_width and
                btn_y <= y <= btn_y + btn_height):
                self._submit_transaction()
                return None

        # Handle form dropdown clicks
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

    def _submit_transaction(self):
        """Save the planned transaction to database."""
        # Custom logging logic: Submitting planned transaction

        # Get form values
        transaction_type = self.type_dropdown.get_selected_value()
        merchant = self.merchant_textbox.get_value()
        amount_str = self.amount_textbox.get_value()
        category = self.category_dropdown.get_selected_value()
        if category == "Other":
            category = self.custom_category_textbox.get_value()
        recurrence = self.recurrence_dropdown.get_selected_value().lower()
        date = self.date_textbox.get_value()
        end_date = self.end_date_textbox.get_value()

        print(f"Form values: type={transaction_type}, merchant={merchant}, amount={amount_str}, category={category}, recurrence={recurrence}, date={date}")

        # Validate required fields
        if not merchant or not amount_str or not date:
            print(f"Validation failed: merchant={bool(merchant)}, amount={bool(amount_str)}, date={bool(date)}")
            return

        try:
            # Parse amount
            amount = float(amount_str)

            # Adjust amount sign based on transaction type
            if transaction_type in ["Expense", "Transfer"]:
                amount = -abs(amount)
            else:  # Income, Refund
                amount = abs(amount)

            # Save to database
            self.repository.create(
                merchant_name=merchant,
                amount=amount,
                category_primary=category,
                recurrence=recurrence,
                date=date,
                end_date=end_date if end_date else None
            )

            # Clear form after successful save
            self._clear_form()

        except ValueError:
            # Invalid amount format
            pass
        except Exception as e:
            # Custom logging logic: Error saving transaction
            pass

    def _clear_form(self):
        """Clear all form fields."""
        self.merchant_textbox.clear()
        self.amount_textbox.clear()
        self.date_textbox.clear()
        self.end_date_textbox.clear()
        self.custom_category_textbox.clear()
        self.type_dropdown.selected_index = 0
        self.category_dropdown.selected_index = 0
        self.recurrence_dropdown.selected_index = 0

    def handle_mouse_move(self, x: float, y: float):
        """Handle mouse movement."""
        # Custom logging logic: Handling mouse movement
        # First let parent handle CategoryEditor interactions
        super().handle_mouse_move(x, y)

        # Handle form dropdown hover
        self.type_dropdown.handle_mouse_move(x, y)
        self.category_dropdown.handle_mouse_move(x, y)
        self.recurrence_dropdown.handle_mouse_move(x, y)

    def handle_key(self, key, scancode, action, mods, window=None):
        """Handle keyboard input."""
        # Custom logging logic: Handling keyboard input
        # First let parent handle CategoryEditor keyboard input
        super().handle_key(key, scancode, action, mods, window)

        # Pass key events to form textboxes
        self.merchant_textbox.handle_key(key, action)
        self.amount_textbox.handle_key(key, action)
        self.date_textbox.handle_key(key, action)
        self.end_date_textbox.handle_key(key, action)

        if self.show_custom_category:
            self.custom_category_textbox.handle_key(key, action)

    def handle_delete(self):
        """Delete selected planned transactions."""
        # Custom logging logic: Deleting planned transactions
        print(f"Delete button clicked")

        # Get selected indices from list
        selected_indices = self.item_list.selected_ids
        print(f"Selected indices: {selected_indices}")
        print(f"Transaction data keys: {list(self.transaction_data.keys())}")

        if not selected_indices:
            print("No items selected")
            return

        # Get selected display strings for verification
        selected_values = self.item_list.get_selected_values()
        print(f"Selected values: {selected_values}")

        # Delete each selected transaction using the index to look up database ID
        for index in selected_indices:
            print(f"Checking index: {index}")
            if index in self.transaction_data:
                # Verify the display string matches what we expect at this index
                expected_display = self.transaction_data[index]['display']
                print(f"Expected display: {expected_display}")
                if expected_display in selected_values:
                    db_id = self.transaction_data[index]['db_id']
                    print(f"Deleting transaction with db_id: {db_id}")
                    self.repository.delete(db_id)
                else:
                    print(f"Display string mismatch")
            else:
                print(f"Index {index} not in transaction_data")

        # Reload data and clear selections
        self.load_data()
        self.item_list.selected_values.clear()
        self.item_list.selected_ids.clear()

    def handle_edit(self):
        """Edit selected planned transaction."""
        # Custom logging logic: Editing planned transaction
        pass

    def handle_add(self):
        """Clear form to add new transaction."""
        # Custom logging logic: Adding new transaction
        self._clear_form()
