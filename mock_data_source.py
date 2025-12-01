"""Data source for testing. Pulls from SQLite database matching Plaid structure."""
import sqlite3
from datetime import datetime
import pandas as pd
from planned_expense_repository import PlannedExpenseRepository
from column_names import TableNames, DBColumnNames, ColumnNames, UserDataColumnNames


class MockDataSource:
    """Mock data source for testing. Matches PlaidClient interface for easy swapping."""

    def __init__(self, db_path="budget_data.db"):
        """Initialize data source with SQLite database.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.planned_expense_repo = PlannedExpenseRepository()
        self.income = self._load_income()
        self.expenses = self._load_expenses()
        self.planned_expenses = pd.DataFrame(self.planned_expense_repo.get_all(active_only=True))

    def _get_connection(self):
        """Get database connection.

        Returns:
            SQLite connection object
        """
        return sqlite3.connect(self.db_path)

    def _load_income(self):
        """Get income transactions from database.

        Income is identified as transactions with positive amounts.

        Returns:
            DataFrame with income data matching expected column names
        """
        conn = self._get_connection()

        query = f"""
            SELECT
                t.{DBColumnNames.DATE.value} as "{ColumnNames.INCOME_DATE_AVAILABLE.value}",
                t.{DBColumnNames.AMOUNT.value} as "{ColumnNames.INCOME_AMOUNT.value}",
                t.{DBColumnNames.MERCHANT_NAME.value} as {ColumnNames.INCOME_NAME.value},
                u.{UserDataColumnNames.DESCRIPTION.value} as {ColumnNames.INCOME_DESCRIPTION.value},
                u.{UserDataColumnNames.TRANSACTION_TYPE.value} as transaction_type,
                t.{DBColumnNames.CATEGORY_PRIMARY.value} as category_primary
            FROM {TableNames.TRANSACTIONS.value} t
            LEFT JOIN {TableNames.USER_TRANSACTION_DATA.value} u
                ON t.{DBColumnNames.TRANSACTION_ID.value} = u.{UserDataColumnNames.TRANSACTION_ID.value}
            WHERE t.{DBColumnNames.AMOUNT.value} > 0
            ORDER BY t.{DBColumnNames.DATE.value} DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        # Convert date strings to datetime objects
        df[ColumnNames.INCOME_DATE_AVAILABLE.value] = pd.to_datetime(df[ColumnNames.INCOME_DATE_AVAILABLE.value])

        return df

    def _load_expenses(self):
        """Get expense transactions from database.

        Expenses are identified as transactions with negative amounts.

        Returns:
            DataFrame with expense data matching expected column names
        """
        conn = self._get_connection()

        query = f"""
            SELECT
                t.{DBColumnNames.DATE.value} as "{ColumnNames.EXPENSE_DATE.value}",
                ABS(t.{DBColumnNames.AMOUNT.value}) as "{ColumnNames.EXPENSE_AMOUNT.value}",
                t.{DBColumnNames.MERCHANT_NAME.value} as {ColumnNames.EXPENSE_NAME.value},
                u.{UserDataColumnNames.DESCRIPTION.value} as {ColumnNames.EXPENSE_DESCRIPTION.value},
                t.{DBColumnNames.CATEGORY_PRIMARY.value},
                t.{DBColumnNames.CATEGORY_DETAILED.value}
            FROM {TableNames.TRANSACTIONS.value} t
            LEFT JOIN {TableNames.USER_TRANSACTION_DATA.value} u
                ON t.{DBColumnNames.TRANSACTION_ID.value} = u.{UserDataColumnNames.TRANSACTION_ID.value}
            WHERE t.{DBColumnNames.AMOUNT.value} < 0
            ORDER BY t.{DBColumnNames.DATE.value} DESC
        """

        df = pd.read_sql_query(query, conn)
        conn.close()

        # Convert date strings to datetime objects
        df[ColumnNames.EXPENSE_DATE.value] = pd.to_datetime(df[ColumnNames.EXPENSE_DATE.value])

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
