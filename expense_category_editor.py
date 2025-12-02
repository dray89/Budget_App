from transaction_editor import CategoryEditor
from mock_data_source import MockDataSource
from column_names import DBColumnNames


class ExpenseCategoryEditor(CategoryEditor):
    """Category editor for expense transactions."""

    def __init__(self, background=None):
        """Initialize the expense category editor.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

        # Load expense transactions directly from unfiltered data
        data_source = MockDataSource()
        expense_transactions = data_source.transactions[data_source.transactions['amount'] < 0].copy()

        # Get categories and merchants from expense transactions
        if not expense_transactions.empty:
            self.get_categories(expense_transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist())
            self.get_merchants(expense_transactions[DBColumnNames.MERCHANT_NAME.value].unique().tolist())
