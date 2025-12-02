from transaction_editor import CategoryEditor
from mock_data_source import MockDataSource


class ExpenseCategoryEditor(CategoryEditor):
    """Category editor for expense transactions."""

    def __init__(self, background=None):
        """Initialize the expense category editor.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

        # Load expense transactions
        data_source = MockDataSource()
        expense_transactions = data_source.expenses

        # Get categories from expense transactions
        if not expense_transactions.empty and 'category_primary' in expense_transactions.columns:
            self.get_categories(expense_transactions['category_primary'].unique().tolist())
