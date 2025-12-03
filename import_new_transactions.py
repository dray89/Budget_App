import sqlite3
import csv
from datetime import datetime
from pathlib import Path
import uuid
import os
from column_names import TransactionType

# Custom logging logic: Importing new CSV transactions to database

# Connect to the correct database (same one MockDataSource uses)
appdata = Path(os.getenv('APPDATA', ''))
db_dir = appdata / 'budget_app'
db_dir.mkdir(parents=True, exist_ok=True)
db_path = db_dir / 'from_plaid.db'
print(f"Using database: {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get existing transactions for duplicate checking (match on date, merchant, amount)
cursor.execute("SELECT date, merchant_name, amount FROM transactions")
existing_transactions = set((row[0], row[1], row[2]) for row in cursor.fetchall())
print(f"Found {len(existing_transactions)} existing transactions")

# Read CSV and insert only new transactions
csv_path = Path(__file__).parent / "transactions.csv"
with open(csv_path, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)

    new_count = 0
    duplicate_count = 0

    for row in reader:
        # Parse the CSV columns
        date_str = row['Transaction date']
        description = row['Description']
        amount = float(row['Amount'])
        status = row['Pending/posted']

        # Convert date from MM/DD/YYYY to YYYY-MM-DD
        date_obj = datetime.strptime(date_str, '%m/%d/%Y')
        date_formatted = date_obj.strftime('%Y-%m-%d')

        # Check if transaction already exists
        transaction_key = (date_formatted, description, amount)
        if transaction_key in existing_transactions:
            duplicate_count += 1
            continue

        # Categorize based on amount: positive = income, negative = expense
        if amount > 0:
            category_primary = TransactionType.INCOME.value
            category_detailed = 'INCOME_OTHER_INCOME'
        else:
            category_primary = TransactionType.GENERAL_SERVICES.value
            category_detailed = 'GENERAL_SERVICES_OTHER_GENERAL_SERVICES'

        # Insert new transaction with same structure as existing data
        cursor.execute("""
            INSERT INTO transactions (
                transaction_id, account_id, amount, iso_currency_code,
                date, authorized_date, pending, merchant_name,
                category_primary, category_detailed, payment_channel
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),                  # transaction_id
            'greenfi_checking_001',             # account_id (same as existing)
            amount,                             # amount
            'USD',                              # iso_currency_code
            date_formatted,                     # date
            date_formatted,                     # authorized_date
            1 if status == 'pending' else 0,   # pending
            description,                        # merchant_name
            category_primary,                   # category_primary from TransactionType enum
            category_detailed,                  # category_detailed
            'other'                             # payment_channel
        ))

        new_count += 1

conn.commit()
print(f"Inserted {new_count} new transactions")
print(f"Skipped {duplicate_count} duplicate transactions")

# Show sample of newly inserted data
if new_count > 0:
    cursor.execute("SELECT date, merchant_name, amount, pending FROM transactions ORDER BY date DESC LIMIT 5")
    print("\nMost recent transactions in database:")
    for row in cursor.fetchall():
        status = "pending" if row[3] else "posted"
        print(f"  {row[0]} | {row[1]} | ${row[2]:.2f} | {status}")

conn.close()
print("\nImport complete!")
