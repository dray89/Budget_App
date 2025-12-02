from transaction_editor import CategoryEditor
from mock_data_source import MockDataSource
from column_names import DBColumnNames


class TransferCategoryEditor(CategoryEditor):
    """Category editor for transfer transactions."""

    def __init__(self, background=None):
        """Initialize the transfer category editor.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)

        # Load transfer transactions
        data_source = MockDataSource()
        transfer_transactions = data_source.transfers

        # Get categories and merchants from transfer transactions
        if not transfer_transactions.empty:
            self.get_categories(transfer_transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist())
            self.get_merchants(transfer_transactions[DBColumnNames.MERCHANT_NAME.value].dropna().unique().tolist())
