import sqlite3
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from enum import Enum


class Recurrence(Enum):
    """Recurrence types for planned transactions."""
    ONCE = 'once'
    DAILY = 'daily'
    WEEKLY = 'weekly'
    MONTHLY = 'monthly'
    YEARLY = 'yearly'


class PlannedTransactionRepository:
    """Repository for managing planned transactions in SQLite database."""

    def __init__(self, db_path: Optional[Path] = None):
        """Initialize the repository and create database if needed.

        Args:
            db_path: Optional custom database path. If None, uses AppData location.
        """
        if db_path is None:
            appdata = Path(os.getenv('APPDATA', ''))
            db_dir = appdata / 'budget_app'
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = db_dir / 'budget.db'

        self.db_path = db_path
        self._initialize_database()

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection with foreign keys enabled.

        Returns:
            SQLite connection object
        """
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize_database(self) -> None:
        """Create database tables if they don't exist."""
        # Custom logging logic: Database initialization
        conn = self._get_connection()
        try:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS planned_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    merchant_name TEXT NOT NULL,
                    amount REAL NOT NULL,
                    category_primary TEXT,
                    recurrence TEXT CHECK(recurrence IN ('once', 'daily', 'weekly', 'monthly', 'yearly')),
                    date TEXT NOT NULL,
                    end_date TEXT,
                    active INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.execute('''
                CREATE TABLE IF NOT EXISTS tags (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL
                )
            ''')

            conn.execute('''
                CREATE TABLE IF NOT EXISTS expense_tags (
                    expense_id INTEGER,
                    tag_id INTEGER,
                    FOREIGN KEY (expense_id) REFERENCES planned_transactions(id) ON DELETE CASCADE,
                    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
                    PRIMARY KEY (expense_id, tag_id)
                )
            ''')

            conn.commit()
        except sqlite3.Error as e:
            # Custom logging logic: Database initialization error
            raise RuntimeError(f"Failed to initialize database: {e}") from e
        finally:
            conn.close()

    def create(
        self,
        merchant_name: str,
        amount: float,
        category_primary: str,
        recurrence: str,
        date: str,
        end_date: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> int:
        """Create a new planned expense.

        Args:
            merchant_name: Merchant/payee name
            amount: Expense amount
            category_primary: Primary category
            recurrence: Recurrence type (once, daily, weekly, monthly, yearly)
            date: Start date in ISO format (YYYY-MM-DD)
            end_date: Optional end date for recurring expenses
            tags: Optional list of tag names

        Returns:
            ID of created expense

        Raises:
            ValueError: If recurrence type is invalid
            RuntimeError: If database operation fails
        """
        # Validate recurrence
        if recurrence not in [r.value for r in Recurrence]:
            raise ValueError(f"Invalid recurrence type: {recurrence}")

        # Custom logging logic: Creating planned expense
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                '''
                INSERT INTO planned_transactions
                (merchant_name, amount, category_primary, recurrence, date, end_date)
                VALUES (?, ?, ?, ?, ?, ?)
                ''',
                (merchant_name, amount, category_primary, recurrence, date, end_date)
            )
            expense_id = cursor.lastrowid

            # Add tags if provided
            if tags:
                for tag_name in tags:
                    self._add_tag_internal(conn, expense_id, tag_name)

            conn.commit()
            return expense_id
        except sqlite3.Error as e:
            conn.rollback()
            raise RuntimeError(f"Failed to create planned expense: {e}") from e
        finally:
            conn.close()

    def update(self, expense_id: int, **kwargs) -> bool:
        """Update a planned expense.

        Args:
            expense_id: ID of expense to update
            **kwargs: Fields to update (merchant_name, amount, category_primary, recurrence,
                     date, end_date, active)

        Returns:
            True if update successful, False if expense not found

        Raises:
            RuntimeError: If database operation fails
        """
        allowed_fields = {'merchant_name', 'amount', 'category_primary', 'recurrence',
                         'date', 'end_date', 'active'}
        fields_to_update = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not fields_to_update:
            return False

        # Add updated_at timestamp
        fields_to_update['updated_at'] = datetime.now().isoformat()

        # Build SET clause
        set_clause = ', '.join(f"{field} = ?" for field in fields_to_update.keys())
        values = list(fields_to_update.values())
        values.append(expense_id)

        # Custom logging logic: Updating planned expense
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                f"UPDATE planned_transactions SET {set_clause} WHERE id = ?",
                values
            )
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            raise RuntimeError(f"Failed to update planned expense: {e}") from e
        finally:
            conn.close()

    def delete(self, expense_id: int) -> bool:
        """Soft delete a planned expense by setting active to 0.

        Args:
            expense_id: ID of expense to delete

        Returns:
            True if deletion successful, False if expense not found

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Deleting planned expense
        return self.update(expense_id, active=0)

    def get_all(self, active_only: bool = True) -> List[Dict]:
        """Get all planned expenses.

        Args:
            active_only: If True, only return active expenses

        Returns:
            List of expense dictionaries

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Retrieving all planned expenses
        conn = self._get_connection()
        try:
            query = "SELECT * FROM planned_transactions"
            if active_only:
                query += " WHERE active = 1"
            query += " ORDER BY created_at DESC"

            cursor = conn.execute(query)
            expenses = [dict(row) for row in cursor.fetchall()]

            # Add tags to each expense
            for expense in expenses:
                expense['tags'] = self.get_tags(expense['id'])

            return expenses
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve planned expenses: {e}") from e
        finally:
            conn.close()

    def get_by_id(self, expense_id: int) -> Optional[Dict]:
        """Get a single planned expense by ID.

        Args:
            expense_id: ID of expense to retrieve

        Returns:
            Expense dictionary or None if not found

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Retrieving planned expense by ID
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                "SELECT * FROM planned_transactions WHERE id = ?",
                (expense_id,)
            )
            row = cursor.fetchone()

            if row is None:
                return None

            expense = dict(row)
            expense['tags'] = self.get_tags(expense_id)
            return expense
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve planned expense: {e}") from e
        finally:
            conn.close()

    def generate_occurrences(
        self,
        start_date: str,
        end_date: str,
        active_only: bool = True
    ) -> List[Dict]:
        """Generate expense occurrences for recurring expenses within date range.

        Args:
            start_date: Start date in ISO format (YYYY-MM-DD)
            end_date: End date in ISO format (YYYY-MM-DD)
            active_only: If True, only process active expenses

        Returns:
            List of expense occurrence dictionaries with calculated dates

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Generating expense occurrences
        expenses = self.get_all(active_only=active_only)
        occurrences = []

        range_start = datetime.fromisoformat(start_date)
        range_end = datetime.fromisoformat(end_date)

        for expense in expenses:
            expense_start = datetime.fromisoformat(expense['start_date'])
            expense_end = None
            if expense['end_date']:
                expense_end = datetime.fromisoformat(expense['end_date'])

            recurrence = expense['recurrence']

            if recurrence == Recurrence.ONCE.value:
                # One-time expense
                if range_start <= expense_start <= range_end:
                    occurrences.append({
                        **expense,
                        'occurrence_date': expense['start_date']
                    })
            else:
                # Recurring expense
                current_date = max(expense_start, range_start)

                while current_date <= range_end:
                    # Check if before expense end_date (if set)
                    if expense_end and current_date > expense_end:
                        break

                    if current_date >= expense_start:
                        occurrences.append({
                            **expense,
                            'occurrence_date': current_date.strftime('%Y-%m-%d')
                        })

                    # Calculate next occurrence
                    if recurrence == Recurrence.DAILY.value:
                        current_date += timedelta(days=1)
                    elif recurrence == Recurrence.WEEKLY.value:
                        current_date += timedelta(weeks=1)
                    elif recurrence == Recurrence.MONTHLY.value:
                        # Add one month
                        month = current_date.month
                        year = current_date.year
                        month += 1
                        if month > 12:
                            month = 1
                            year += 1
                        try:
                            current_date = current_date.replace(month=month, year=year)
                        except ValueError:
                            # Handle day overflow (e.g., Jan 31 -> Feb 28)
                            current_date = current_date.replace(
                                month=month,
                                year=year,
                                day=1
                            ) + timedelta(days=30)
                            current_date = current_date.replace(day=1)
                    elif recurrence == Recurrence.YEARLY.value:
                        current_date = current_date.replace(year=current_date.year + 1)

        return sorted(occurrences, key=lambda x: x['occurrence_date'])

    def _add_tag_internal(self, conn: sqlite3.Connection, expense_id: int, tag_name: str) -> None:
        """Internal method to add tag using existing connection.

        Args:
            conn: Database connection
            expense_id: ID of expense
            tag_name: Name of tag
        """
        # Get or create tag
        cursor = conn.execute("SELECT id FROM tags WHERE name = ?", (tag_name,))
        row = cursor.fetchone()

        if row:
            tag_id = row['id']
        else:
            cursor = conn.execute("INSERT INTO tags (name) VALUES (?)", (tag_name,))
            tag_id = cursor.lastrowid

        # Link tag to expense (ignore if already exists)
        try:
            conn.execute(
                "INSERT INTO expense_tags (expense_id, tag_id) VALUES (?, ?)",
                (expense_id, tag_id)
            )
        except sqlite3.IntegrityError:
            # Tag already associated, ignore
            pass

    def add_tag(self, expense_id: int, tag_name: str) -> bool:
        """Associate a tag with an expense.

        Args:
            expense_id: ID of expense
            tag_name: Name of tag

        Returns:
            True if tag added, False if expense not found

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Adding tag to expense
        conn = self._get_connection()
        try:
            # Verify expense exists
            cursor = conn.execute(
                "SELECT id FROM planned_transactions WHERE id = ?",
                (expense_id,)
            )
            if not cursor.fetchone():
                return False

            self._add_tag_internal(conn, expense_id, tag_name)
            conn.commit()
            return True
        except sqlite3.Error as e:
            conn.rollback()
            raise RuntimeError(f"Failed to add tag: {e}") from e
        finally:
            conn.close()

    def remove_tag(self, expense_id: int, tag_name: str) -> bool:
        """Remove a tag association from an expense.

        Args:
            expense_id: ID of expense
            tag_name: Name of tag to remove

        Returns:
            True if tag removed, False if tag or expense not found

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Removing tag from expense
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                '''
                DELETE FROM expense_tags
                WHERE expense_id = ? AND tag_id = (
                    SELECT id FROM tags WHERE name = ?
                )
                ''',
                (expense_id, tag_name)
            )
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            conn.rollback()
            raise RuntimeError(f"Failed to remove tag: {e}") from e
        finally:
            conn.close()

    def get_tags(self, expense_id: int) -> List[str]:
        """Get all tags associated with an expense.

        Args:
            expense_id: ID of expense

        Returns:
            List of tag names

        Raises:
            RuntimeError: If database operation fails
        """
        # Custom logging logic: Retrieving tags for expense
        conn = self._get_connection()
        try:
            cursor = conn.execute(
                '''
                SELECT t.name
                FROM tags t
                JOIN expense_tags et ON t.id = et.tag_id
                WHERE et.expense_id = ?
                ORDER BY t.name
                ''',
                (expense_id,)
            )
            return [row['name'] for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to retrieve tags: {e}") from e
        finally:
            conn.close()
