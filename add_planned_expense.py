from enum import Enum
from transaction_form_base import TransactionFormBase, TransactionFormBaseConstants


class AddPlannedExpenseConstants(Enum):
    """Add Planned Expense screen configuration constants."""

    # Title
    TITLE_TEXT = "Add Planned Expense"

    # Section headers
    FORM_SECTION_TEXT = "Expense Details"


class AddPlannedExpense(TransactionFormBase):
    """Add Planned Expense view for adding new planned expense transactions."""

    def __init__(self, income=None, expenses=None, planned_expenses=None, background=None):
        """Initialize the add planned expense view.

        Args:
            income: Not used (for interface compatibility)
            expenses: Not used (for interface compatibility)
            planned_expenses: Not used (for interface compatibility)
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

    def draw_form_section(self):
        """Draw form section for adding planned expense."""
        self.draw_section_header(
            AddPlannedExpenseConstants.FORM_SECTION_TEXT.value,
            TransactionFormBaseConstants.SECTION_HEADER_SIZE.value,
            TransactionFormBaseConstants.START_X_OFFSET.value,
            TransactionFormBaseConstants.SECTION_HEADER_COLOR.value,
            30
        )

        # TODO: Add form fields for planned expense

    def draw(self):
        """Draw the add planned expense view."""
        self.start_y = TransactionFormBaseConstants.START_Y.value
        self.draw_title(
            AddPlannedExpenseConstants.TITLE_TEXT.value,
            TransactionFormBaseConstants.TITLE_SIZE.value,
            TransactionFormBaseConstants.START_X_OFFSET.value,
            TransactionFormBaseConstants.TEXT_PRIMARY.value,
            TransactionFormBaseConstants.TITLE_BOTTOM_MARGIN.value
        )
        self.draw_form_section()
