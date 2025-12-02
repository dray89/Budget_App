from transaction_editor import CategoryEditor
from mock_data_source import MockDataSource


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

        # Get categories from income transactions
        if not income_transactions.empty and 'category_primary' in income_transactions.columns:
            self.get_categories(income_transactions['category_primary'].unique().tolist())
