"""Repository for managing transactions in SQLite database."""
import sqlite3
from typing import List, Optional
from column_names import TableNames, DBColumnNames


class TransactionRepository:
    """Repository for transaction database operations."""

    def __init__(self, db_path: str = "budget_data.db"):
        """Initialize repository with database path.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_user_merchant_table()

    def _get_connection(self):
        """Get database connection.

        Returns:
            SQLite connection object
        """
        return sqlite3.connect(self.db_path)

    def _ensure_user_merchant_table(self):
        """Create user_merchant_categories table if it doesn't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_merchant_categories (
                merchant_name TEXT PRIMARY KEY,
                category_primary TEXT NOT NULL,
                type TEXT
            )
        """)

        conn.commit()
        conn.close()

    def update_category_by_merchant(self, merchant_names: List[str], category_primary: str, category_detailed: Optional[str] = None) -> int:
        """Update category for all transactions matching merchant names.

        Stores category overrides in user_merchant_categories table with original transaction type.

        Args:
            merchant_names: List of merchant names to update
            category_primary: New primary category value
            category_detailed: Optional detailed category value (currently not stored)

        Returns:
            Number of rows updated
        """
        if not merchant_names:
            return 0

        conn = self._get_connection()
        cursor = conn.cursor()

        # Insert or replace merchant category overrides
        rows_updated = 0
        for merchant_name in merchant_names:
            # Get the original transaction type for this merchant
            cursor.execute(f"""
                SELECT {DBColumnNames.AMOUNT.value}
                FROM {TableNames.TRANSACTIONS.value}
                WHERE {DBColumnNames.MERCHANT_NAME.value} = ?
                LIMIT 1
            """, (merchant_name,))

            result = cursor.fetchone()
            if result:
                amount = result[0]
                # Determine type based on amount
                if amount > 0:
                    txn_type = 'income'
                elif amount < 0:
                    txn_type = 'expense'
                else:
                    txn_type = 'transfer'
            else:
                txn_type = None

            cursor.execute("""
                INSERT OR REPLACE INTO user_merchant_categories (merchant_name, category_primary, type)
                VALUES (?, ?, ?)
            """, (merchant_name, category_primary, txn_type))
            rows_updated += cursor.rowcount

        conn.commit()
        conn.close()

        return rows_updated

    def get_unique_merchants(self) -> List[str]:
        """Get list of unique merchant names from transactions.

        Returns:
            List of unique merchant names
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        query = f"""
            SELECT DISTINCT {DBColumnNames.MERCHANT_NAME.value}
            FROM {TableNames.TRANSACTIONS.value}
            WHERE {DBColumnNames.MERCHANT_NAME.value} IS NOT NULL
            ORDER BY {DBColumnNames.MERCHANT_NAME.value}
        """

        cursor.execute(query)
        merchants = [row[0] for row in cursor.fetchall()]

        conn.close()

        return merchants

    def get_unique_categories(self) -> List[str]:
        """Get list of unique primary categories from transactions.

        Returns:
            List of unique primary categories
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        query = f"""
            SELECT DISTINCT {DBColumnNames.CATEGORY_PRIMARY.value}
            FROM {TableNames.TRANSACTIONS.value}
            WHERE {DBColumnNames.CATEGORY_PRIMARY.value} IS NOT NULL
            ORDER BY {DBColumnNames.CATEGORY_PRIMARY.value}
        """

        cursor.execute(query)
        categories = [row[0] for row in cursor.fetchall()]

        conn.close()

        return categories
