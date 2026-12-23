"""Data source for testing. Pulls from SQLite database matching Plaid structure."""
import sqlite3
from datetime import datetime, timedelta
import pandas as pd
from planned_transaction_repository import PlannedTransactionRepository
from transaction_repository import TransactionRepository
from column_names import TableNames, DBColumnNames, UserDataColumnNames, TransactionType
from pathlib import Path
import os 

class MockDataSource:
    """Mock data source for testing. Matches PlaidClient interface for easy swapping."""

    def __init__(self, db_path=None):
        """Initialize data source with SQLite database.

        Args:
            db_path: Path to SQLite database file. If None, uses AppData location.
        """
        if db_path is None:
            db_path = self.access_database('from_plaid.db')

        self.db_path = db_path
        self.planned_db_path = self.access_database('user_added_transactions.db')

        # Load all transactions once from database
        self.merchant_categories = self.load_merchant_categories()
  

    def access_database(self, db_name, db_dir='budget_app'):
        appdata = Path(os.getenv('APPDATA', ''))
        db_dir = appdata / db_dir
        db_dir.mkdir(parents=True, exist_ok=True)
        db_path = db_dir / db_name
        return db_path

    @property
    def planned_transaction_repo(self):
        return PlannedTransactionRepository(db_path=self.planned_db_path)

    @property
    def transaction_repository(self):
        return TransactionRepository(str(self.db_path))

    @property
    def transactions_corrected(self):
        return self.apply_user_categories()

    @property
    def income(self):
        # Split into filtered datasets
        return self._filter_income(self.transactions_corrected)

    @property
    def expenses(self):
        return self._filter_expenses(self.transactions_corrected)

    @property
    def transfers(self):
        return self._filter_transfers(self.transactions_corrected)

    def _reload_actual_transactions(self):
        repo = TransactionRepository(str(self.db_path))
        return repo

    def _reload_planned_transactions(self):
        """Reload planned transactions from database.

        Returns:
            List of all active planned transactions
        """
        # Custom logging logic: Reloading planned transactions from database
        repo = PlannedTransactionRepository(db_path=self.access_database('user_added_transactions.db'))
        return repo.get_all(active_only=True)

    @property
    def planned_expenses(self):
        """Get planned transactions filtered to expenses (negative amounts, excluding transfers)."""
        all_planned = self._reload_planned_transactions()
        expenses = [t for t in all_planned if t.get(DBColumnNames.AMOUNT.value, 0) < 0 and
                    t.get(DBColumnNames.CATEGORY_PRIMARY.value, '').upper() not in [TransactionType.TRANSFER_IN.value.upper(), TransactionType.TRANSFER_OUT.value.upper()]]
        return pd.DataFrame(expenses)

    @property
    def planned_income(self):
        """Get planned transactions filtered to income (positive amounts, excluding transfers)."""
        all_planned = self._reload_planned_transactions()
        income = [t for t in all_planned if t.get(DBColumnNames.AMOUNT.value, 0) > 0 and
                  t.get(DBColumnNames.CATEGORY_PRIMARY.value, '').upper() not in [TransactionType.TRANSFER_IN.value.upper(), TransactionType.TRANSFER_OUT.value.upper()]]
        return pd.DataFrame(income)

    @property
    def planned_transfers(self):
        """Get planned transactions filtered to transfers."""
        all_planned = self._reload_planned_transactions()
        transfers = [t for t in all_planned if t.get(DBColumnNames.CATEGORY_PRIMARY.value, '').upper() in
                     [TransactionType.TRANSFER_IN.value.upper(), TransactionType.TRANSFER_OUT.value.upper()]]
        return pd.DataFrame(transfers)


    def _get_connection(self):
        """Get database connection.

        Returns:
            SQLite connection object
        """
        return sqlite3.connect(self.db_path)

    @property
    def transactions(self):
        """Load all transactions from database once.

        Returns:
            DataFrame with all transactions
        """
        conn = self._get_connection()

        query = f"""
            SELECT
                t.{DBColumnNames.TRANSACTION_ID.value},
                t.{DBColumnNames.DATE.value},
                t.{DBColumnNames.AMOUNT.value},
                t.{DBColumnNames.MERCHANT_NAME.value},
                t.{DBColumnNames.CATEGORY_PRIMARY.value},
                t.{DBColumnNames.CATEGORY_DETAILED.value}
            FROM {TableNames.TRANSACTIONS.value} t
            ORDER BY t.{DBColumnNames.DATE.value} DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        # Convert date strings to datetime objects
        df[DBColumnNames.DATE.value] = pd.to_datetime(df[DBColumnNames.DATE.value])

        return df

    def load_merchant_categories(self):
        """Load user merchant category overrides from database.

        Returns:
            DataFrame with merchant_name, category_primary, and type columns
        """
        conn = self._get_connection()
        query = f"""
            SELECT {DBColumnNames.MERCHANT_NAME.value}, {DBColumnNames.CATEGORY_PRIMARY.value}, {UserDataColumnNames.TYPE.value}
            FROM user_merchant_categories
        """

        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def apply_user_categories(self):
        """Apply user category overrides to transactions by merchant name.

        Args:
            transactions: DataFrame of transactions

        Returns:
            DataFrame with user categories applied
        """
        suffix = "_override"
        transactions = self.transactions
        if self.merchant_categories.empty:
            return transactions

        # Create a copy to avoid modifying original
        df = transactions.copy()

        # Add transaction type column based on amount
        df[UserDataColumnNames.TYPE.value] = df[DBColumnNames.AMOUNT.value].apply(
            lambda x: TransactionType.INCOME.value if x > 0 else (TransactionType.BANK_FEES.value if x < 0 else 'transfer')
        )
        merchant_columns = list(self.merchant_categories.columns)
        # Merge on merchant name and type
        df = df.merge(
            self.merchant_categories,
            on=[DBColumnNames.MERCHANT_NAME.value, UserDataColumnNames.TYPE.value],
            how='left',
            suffixes=('', suffix)
        )

        # Replace category where override exists
        override_col = DBColumnNames.CATEGORY_PRIMARY.value + suffix
        mask = df[override_col].notna()
        df.loc[mask, DBColumnNames.CATEGORY_PRIMARY.value] = df.loc[mask, override_col]

        merchant_columns = [x + suffix for x in merchant_columns]
        df = df.drop(columns=[merchant_columns], errors='ignore')

        return df 


    def _filter_income(self, transactions):
        """Filter transactions to get actual income only (no transfers, including refunds).

        Args:
            transactions: All transactions DataFrame

        Returns:
            DataFrame with income data
        """
        # Filter to positive amounts, excluding transfers
        df = transactions[transactions[DBColumnNames.AMOUNT.value] > 0].copy()
        df = df[~df[DBColumnNames.CATEGORY_PRIMARY.value].str.upper().str.contains('TRANSFER', na=False)]

        return df

    def _filter_expenses(self, transactions):
        """Filter transactions to get actual expenses only (no transfers).

        Args:
            transactions: All transactions DataFrame

        Returns:
            DataFrame with expense data
        """
        # Filter to negative amounts, excluding transfers
        df = transactions[transactions[DBColumnNames.AMOUNT.value] < 0].copy()
        df = df[~df[DBColumnNames.CATEGORY_PRIMARY.value].str.upper().str.contains('TRANSFER', na=False)]

        return df

    def _filter_transfers(self, transactions):
        """Filter transactions to get only transfers (TRANSFER_IN and TRANSFER_OUT).

        Args:
            transactions: All transactions DataFrame

        Returns:
            DataFrame with transfer data
        """
        # Filter to only transfers
        df = transactions[transactions[DBColumnNames.CATEGORY_PRIMARY.value].str.upper().str.contains('TRANSFER', na=False)].copy()

        return df

    def get_all_transactions(self):
        """Get all transactions from database.

        Returns:
            DataFrame with all transaction data
        """
        conn = self._get_connection()

        query = f"""
            SELECT *
            FROM {TableNames.TRANSACTIONS.value}
            ORDER BY {DBColumnNames.DATE.value} DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        return df

    def get_transactions_by_category(self, category_primary=None):
        """Get transactions filtered by category.

        Args:
            category_primary: Primary category to filter by

        Returns:
            DataFrame with filtered transactions
        """
        conn = self._get_connection()

        if category_primary:
            query = f"""
                SELECT *
                FROM {TableNames.TRANSACTIONS.value}
                WHERE {DBColumnNames.CATEGORY_PRIMARY.value} = ?
                ORDER BY {DBColumnNames.DATE.value} DESC
            """
            df = pd.read_sql_query(query, conn, params=(category_primary,))
        else:
            query = f"""
                SELECT *
                FROM {TableNames.TRANSACTIONS.value}
                ORDER BY {DBColumnNames.DATE.value} DESC
            """
            df = pd.read_sql_query(query, conn)

        conn.close()
        return df

    def get_transactions_by_date_range(self, start_date, end_date):
        """Get transactions within date range.

        Args:
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)

        Returns:
            DataFrame with transactions in date range
        """
        conn = self._get_connection()

        query = f"""
            SELECT *
            FROM {TableNames.TRANSACTIONS.value}
            WHERE {DBColumnNames.DATE.value} BETWEEN ? AND ?
            ORDER BY {DBColumnNames.DATE.value} DESC
        """

        df = pd.read_sql_query(query, conn, params=(start_date, end_date))
        conn.close()

        return df

    def get_summary_by_category(self):
        """Get spending summary grouped by category.

        Returns:
            DataFrame with category totals
        """
        conn = self._get_connection()

        query = f"""
            SELECT
                {DBColumnNames.CATEGORY_PRIMARY.value},
                {DBColumnNames.CATEGORY_DETAILED.value},
                COUNT(*) as transaction_count,
                SUM(CASE WHEN {DBColumnNames.AMOUNT.value} < 0 THEN ABS({DBColumnNames.AMOUNT.value}) ELSE 0 END) as total_expenses,
                SUM(CASE WHEN {DBColumnNames.AMOUNT.value} > 0 THEN {DBColumnNames.AMOUNT.value} ELSE 0 END) as total_income
            FROM {TableNames.TRANSACTIONS.value}
            GROUP BY {DBColumnNames.CATEGORY_PRIMARY.value}, {DBColumnNames.CATEGORY_DETAILED.value}
            ORDER BY total_expenses DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        return df
