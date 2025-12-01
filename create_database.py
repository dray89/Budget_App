"""Create SQLite database with schema matching Plaid API transaction structure."""
import sqlite3
from pathlib import Path


def create_database(db_path: str = "budget_data.db"):
    """Create SQLite database with Plaid-compatible transaction schema.

    Args:
        db_path: Path to the database file to create
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Main transactions table matching Plaid API structure
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            -- Primary identification
            transaction_id TEXT PRIMARY KEY,
            account_id TEXT NOT NULL,

            -- Financial details
            amount REAL NOT NULL,
            iso_currency_code TEXT,
            unofficial_currency_code TEXT,

            -- Temporal information
            date TEXT NOT NULL,
            authorized_date TEXT,
            datetime TEXT,
            authorized_datetime TEXT,

            -- Transaction status
            pending INTEGER NOT NULL DEFAULT 0,
            pending_transaction_id TEXT,

            -- Merchant information
            merchant_name TEXT,
            merchant_entity_id TEXT,

            -- Location data (flattened from nested object)
            location_address TEXT,
            location_city TEXT,
            location_region TEXT,
            location_postal_code TEXT,
            location_country TEXT,
            location_lat REAL,
            location_lon REAL,
            location_store_number TEXT,

            -- Payment metadata (flattened from nested object)
            payment_meta_reference_number TEXT,
            payment_meta_ppd_id TEXT,
            payment_meta_payee TEXT,
            payment_meta_payer TEXT,
            payment_meta_payment_method TEXT,
            payment_meta_payment_processor TEXT,

            -- Categorization (flattened from nested object)
            category_primary TEXT,
            category_detailed TEXT,
            category_confidence_level TEXT,

            -- Additional fields
            payment_channel TEXT,
            transaction_code TEXT
        )
    """)

    # Counterparties table (one-to-many relationship)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS counterparties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id TEXT NOT NULL,
            name TEXT NOT NULL,
            type TEXT,
            website TEXT,
            logo_url TEXT,
            FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
        )
    """)

    # User data table for custom fields
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_transaction_data (
            transaction_id TEXT PRIMARY KEY,
            description TEXT,
            notes TEXT,
            transaction_type TEXT DEFAULT 'income',
            FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
        )
    """)

    # Create indexes for common queries
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_transactions_date
        ON transactions(date)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_transactions_account
        ON transactions(account_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_transactions_merchant
        ON transactions(merchant_name)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_transactions_category
        ON transactions(category_primary, category_detailed)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_transactions_pending
        ON transactions(pending)
    """)

    conn.commit()
    conn.close()

    print(f"Database created successfully at {db_path}")
    print("\nTables created:")
    print("  - transactions (main table with Plaid structure)")
    print("  - counterparties (related parties for each transaction)")
    print("\nIndexes created for: date, account_id, merchant_name, category, pending")


if __name__ == "__main__":
    create_database()
