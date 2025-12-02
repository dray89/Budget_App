"""Data source for testing. Pulls from SQLite database matching Plaid structure."""
import sqlite3
from datetime import datetime
import pandas as pd
from planned_expense_repository import PlannedExpenseRepository
from column_names import TableNames, DBColumnNames, ColumnNames, UserDataColumnNames, TransactionType


class MockDataSource:
    """Mock data source for testing. Matches PlaidClient interface for easy swapping."""

    def __init__(self, db_path="budget_data.db"):
        """Initialize data source with SQLite database.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.planned_expense_repo = PlannedExpenseRepository()

        # Load all transactions once from database
        self.transactions = self._load_all_transactions()

        # Split into filtered datasets
        self.income = self._filter_income(self.transactions)
        self.expenses = self._filter_expenses(self.transactions)
        self.transfers = self._filter_transfers(self.transactions)
        self.planned_expenses = pd.DataFrame(self.planned_expense_repo.get_all(active_only=True))

    def _get_connection(self):
        """Get database connection.

        Returns:
            SQLite connection object
        """
        return sqlite3.connect(self.db_path)

    def _load_all_transactions(self):
        """Load all transactions from database once.

        Returns:
            DataFrame with all transactions
        """
        conn = self._get_connection()

        query = f"""
            SELECT
                t.{DBColumnNames.DATE.value} as date,
                t.{DBColumnNames.AMOUNT.value} as amount,
                t.{DBColumnNames.MERCHANT_NAME.value} as merchant_name,
                t.{DBColumnNames.CATEGORY_PRIMARY.value} as category_primary,
                t.{DBColumnNames.CATEGORY_DETAILED.value} as category_detailed
            FROM {TableNames.TRANSACTIONS.value} t
            ORDER BY t.{DBColumnNames.DATE.value} DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        # Convert date strings to datetime objects
        df['date'] = pd.to_datetime(df['date'])

        return df

    def _filter_income(self, transactions):
        """Filter transactions to get actual income only (no transfers, no refunds).

        Args:
            transactions: All transactions DataFrame

        Returns:
            DataFrame with income data matching expected column names
        """
        # Filter to positive amounts and INCOME category, excluding refunds
        df = transactions[transactions['amount'] > 0].copy()
        df = df[df['category_primary'].str.upper() == TransactionType.INCOME.value.upper()]
        df = df[~df['category_detailed'].str.upper().str.contains('REFUND', na=False)]

        # Rename columns to match expected format
        df = df.rename(columns={
            'date': ColumnNames.INCOME_DATE_AVAILABLE.value,
            'amount': ColumnNames.INCOME_AMOUNT.value,
            'merchant_name': ColumnNames.INCOME_NAME.value
        })
        df[ColumnNames.INCOME_DESCRIPTION.value] = df[ColumnNames.INCOME_NAME.value]

        return df

    def _filter_expenses(self, transactions):
        """Filter transactions to get actual expenses only (no transfers).

        Args:
            transactions: All transactions DataFrame

        Returns:
            DataFrame with expense data matching expected column names
        """
        # Filter to negative amounts, excluding transfers
        df = transactions[transactions['amount'] < 0].copy()
        df = df[~df['category_primary'].str.upper().str.contains('TRANSFER', na=False)]

        # Convert to positive amounts and rename columns
        df['amount'] = df['amount'].abs()
        df = df.rename(columns={
            'date': ColumnNames.EXPENSE_DATE.value,
            'amount': ColumnNames.EXPENSE_AMOUNT.value,
            'merchant_name': ColumnNames.EXPENSE_NAME.value
        })
        df[ColumnNames.EXPENSE_DESCRIPTION.value] = df[ColumnNames.EXPENSE_NAME.value]

        return df

    def _filter_transfers(self, transactions):
        """Filter transactions to get only transfers (TRANSFER_IN and TRANSFER_OUT).

        Args:
            transactions: All transactions DataFrame

        Returns:
            DataFrame with transfer data split into income (TRANSFER_IN) and expenses (TRANSFER_OUT)
        """
        # Filter to only transfers
        df = transactions[transactions['category_primary'].str.upper().str.contains('TRANSFER', na=False)].copy()

        # The transfers view will split this by amount sign and rename columns appropriately
        # Keep the base columns: date, amount, merchant_name, category_primary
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
