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
        self._ensure_user_item_table()

    def _get_connection(self):
        """Get database connection.

        Returns:
            SQLite connection object
        """
        return sqlite3.connect(self.db_path)

    def _ensure_user_item_table(self):
        """Create user_item_categories table if it doesn't exist."""
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_merchant_categories (
                item_name TEXT PRIMARY KEY,
                category_primary TEXT NOT NULL,
                type TEXT
            )
        """)

        conn.commit()
        conn.close()

    def update_category_by_item(self, item_names: List[str], category_primary: str, category_detailed: Optional[str] = None) -> int:
        """Update category for all transactions matching item names.

        Stores category overrides in user_item_categories table with original transaction type.

        Args:
            item_names: List of item names to update
            category_primary: New primary category value
            category_detailed: Optional detailed category value (currently not stored)

        Returns:
            Number of rows updated
        """
        if not item_names:
            return 0

        conn = self._get_connection()
        cursor = conn.cursor()

        # Insert or replace item category overrides
        rows_updated = 0
        for item_name in item_names:
            # Get the original transaction type for this item
            cursor.execute(f"""
                SELECT {DBColumnNames.AMOUNT.value}
                FROM {TableNames.TRANSACTIONS.value}
                WHERE {DBColumnNames.MERCHANT_NAME.value} = ?
                LIMIT 1
            """, (item_name,))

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
            """, (item_name, category_primary, txn_type))
            rows_updated += cursor.rowcount

        conn.commit()
        conn.close()

        return rows_updated

    def get_unique_merchants(self) -> List[str]:
        """Get list of unique item names from transactions.

        Returns:
            List of unique item names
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
        items = [row[0] for row in cursor.fetchall()]

        conn.close()

        return items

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

    
    def delete_transactions_by_ids(self, transaction_ids: List[str]) -> int:
        """Delete transactions matching the given transaction IDs.

        Args:
            transaction_ids: List of transaction_id values to delete

        Returns:
            Number of rows deleted
        """
        if not transaction_ids:
            return 0

        conn = self._get_connection()
        cursor = conn.cursor()

        # (?,?,?) placeholders for parameterized query. looks for the values in the transaction_ids list
        placeholders = ", ".join(["?"] * len(transaction_ids))
        cursor.execute(
            f"""
            DELETE FROM {TableNames.TRANSACTIONS.value}
            WHERE {DBColumnNames.TRANSACTION_ID.value} IN ({placeholders})
            """,
            transaction_ids,
        )
        rows_deleted = cursor.rowcount

        conn.commit()
        conn.close()

        return rows_deleted

    def get_transaction_by_id(self, transaction_id: str) -> Optional[dict]:
        """Fetch a single transaction row by transaction_id.

        Args:
            transaction_id: Primary key of the transaction

        Returns:
            Dict with transaction fields, or None if not found
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            f"""
            SELECT {DBColumnNames.TRANSACTION_ID.value},
                   {DBColumnNames.DATE.value},
                   {DBColumnNames.MERCHANT_NAME.value},
                   {DBColumnNames.AMOUNT.value},
                   {DBColumnNames.CATEGORY_PRIMARY.value}
            FROM {TableNames.TRANSACTIONS.value}
            WHERE {DBColumnNames.TRANSACTION_ID.value} = ?
            """,
            (transaction_id,),
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return {
            DBColumnNames.TRANSACTION_ID.value: row[0],
            DBColumnNames.DATE.value: row[1],
            DBColumnNames.MERCHANT_NAME.value: row[2],
            DBColumnNames.AMOUNT.value: row[3],
            DBColumnNames.CATEGORY_PRIMARY.value: row[4],
        }

    def update_transaction_by_id(
        self,
        transaction_id: str,
        date: str,
        merchant_name: str,
        amount: float,
        category_primary: str,
    ) -> bool:
        """Update all editable fields of a single transaction by transaction_id.

        Args:
            transaction_id: Primary key of the transaction
            date: Normalized date string (YYYY-MM-DD)
            merchant_name: Merchant / payee name
            amount: Signed transaction amount
            category_primary: Primary category string

        Returns:
            True if a row was updated, False otherwise
        """
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            f"""
            UPDATE {TableNames.TRANSACTIONS.value}
            SET {DBColumnNames.DATE.value} = ?,
                {DBColumnNames.MERCHANT_NAME.value} = ?,
                {DBColumnNames.AMOUNT.value} = ?,
                {DBColumnNames.CATEGORY_PRIMARY.value} = ?
            WHERE {DBColumnNames.TRANSACTION_ID.value} = ?
            """,
            (date, merchant_name, amount, category_primary, transaction_id),
        )
        updated = cursor.rowcount > 0

        conn.commit()
        conn.close()

        return updated