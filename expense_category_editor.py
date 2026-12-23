from transaction_editor import CategoryEditor
from mock_data_source import MockDataSource
from column_names import DBColumnNames
import pandas as pd 

class ExpenseCategoryEditor(CategoryEditor):
    """Category editor for expense transactions."""

    def __init__(self, background=None):
        """Initialize the expense category editor.

        Args:
            background: The shared Background instance for text cutout effects
        """
        super().__init__(background)
        self.show_merchants = False
        self.title = "Expenses"
        self.load_data()

    def load_data(self):
        # Load expense transactions directly from unfiltered data
        data_source = MockDataSource()
        expense_transactions = data_source.transactions_corrected[data_source.transactions_corrected['amount'] < 0].copy()
        transaction_list = []
        self.item_id_map = {}
        if self.show_merchants:
            merchants = expense_transactions[DBColumnNames.MERCHANT_NAME.value].unique().tolist()
            #Add currently recorded category
            for merchant in merchants:
                merchant_rows = expense_transactions[expense_transactions[DBColumnNames.MERCHANT_NAME.value] == merchant]
                categories = merchant_rows[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist()
                category_str = ', '.join(categories) if categories else 'N/A'
                transaction_list.append(f"{merchant} | {category_str}")
        else:
            expense_transactions = expense_transactions.sort_values(DBColumnNames.DATE.value, ascending=True)
            for _, row in expense_transactions.iterrows():
                #Merchant
                merchant = row[DBColumnNames.MERCHANT_NAME.value] if pd.notna(row[DBColumnNames.MERCHANT_NAME.value]) else 'N/A'
                #Date
                date_val = row[DBColumnNames.DATE.value]
                date_str = date_val.strftime('%m/%d/%Y') if hasattr(date_val, 'strftime') else 'N/A'
                #Amount
                amount = abs(row[DBColumnNames.AMOUNT.value]) if pd.notna(row[DBColumnNames.AMOUNT.value]) else 0
                #Currently recorded Category
                category = row[DBColumnNames.CATEGORY_PRIMARY.value] if pd.notna(row[DBColumnNames.CATEGORY_PRIMARY.value]) else 'N/A'

                txn_id = row[DBColumnNames.TRANSACTION_ID.value]
                display_text = f"{merchant} | {date_str} | ${amount:,.2f} | {category}"
                self.item_id_map[display_text] = txn_id
                transaction_list.append(display_text)

        # Get categories and merchants from expense transactions
        if not expense_transactions.empty:
            self.get_categories(expense_transactions[DBColumnNames.CATEGORY_PRIMARY.value].unique().tolist())
            self.get_items(transaction_list, sort_alphabetically=self.show_merchants)
        else:
            # Initialize with empty data when no expenses exist
            self.get_categories([])
            self.get_items([])
