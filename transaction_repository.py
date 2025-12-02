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

    def _get_connection(self):
        """Get database connection.

        Returns:
            SQLite connection object
        """
        return sqlite3.connect(self.db_path)

    def update_category_by_merchant(self, merchant_names: List[str], category_primary: str, category_detailed: Optional[str] = None) -> int:
        """Update category for all transactions matching merchant names.

        Args:
            merchant_names: List of merchant names to update
            category_primary: New primary category value
            category_detailed: Optional detailed category value

        Returns:
            Number of rows updated
        """
        if not merchant_names:
            return 0

        conn = self._get_connection()
        cursor = conn.cursor()

        placeholders = ",".join("?" * len(merchant_names))
        params = [category_primary]

        if category_detailed:
            query = f"""
                UPDATE {TableNames.TRANSACTIONS.value}
                SET {DBColumnNames.CATEGORY_PRIMARY.value} = ?,
                    {DBColumnNames.CATEGORY_DETAILED.value} = ?
                WHERE {DBColumnNames.MERCHANT_NAME.value} IN ({placeholders})
            """
            params.append(category_detailed)
            params.extend(merchant_names)
        else:
            query = f"""
                UPDATE {TableNames.TRANSACTIONS.value}
                SET {DBColumnNames.CATEGORY_PRIMARY.value} = ?
                WHERE {DBColumnNames.MERCHANT_NAME.value} IN ({placeholders})
            """
            params.extend(merchant_names)

        cursor.execute(query, params)
        rows_updated = cursor.rowcount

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
