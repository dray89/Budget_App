from transaction_editor import CategoryEditor
from mock_data_source import MockDataSource
from column_names import DBColumnNames


class IncomeCategoryEditor(CategoryEditor):
    """Category editor for income transactions."""

    def __init__(self, background=None):
        """Initialize the income category editor.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

        # Load income transactions
        data_source = MockDataSource()
        income_transactions = data_source.income

        # Get categories and merchants from income transactions
        if not income_transactions.empty:
            self.get_categories(income_transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist())
            self.get_merchants(income_transactions[DBColumnNames.MERCHANT_NAME.value].dropna().unique().tolist())
