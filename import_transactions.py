"""Import bank transaction CSV data into SQLite database matching Plaid structure."""
import sqlite3
import csv
import uuid
from datetime import datetime
from pathlib import Path


def parse_bank_csv_to_plaid_format(csv_path: str) -> list:
    """Parse bank CSV and convert to Plaid transaction format.

    Args:
        csv_path: Path to the bank transaction CSV file

    Returns:
        List of transaction dictionaries in Plaid format
    """
    transactions = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            # Parse date (format: MM/DD/YYYY)
            try:
                date_str = row['Transaction date']
                date_obj = datetime.strptime(date_str, '%m/%d/%Y')
                formatted_date = date_obj.strftime('%Y-%m-%d')
            except (ValueError, KeyError) as e:
                print(f"Error parsing date: {e}")
                continue

            # Parse amount
            try:
                amount = float(row['Amount'])
            except (ValueError, KeyError) as e:
                print(f"Error parsing amount: {e}")
                continue

            # Parse pending status
            pending = 1 if row.get('Pending/posted', '').lower() == 'pending' else 0

            # Extract merchant name and categorize
            description = row.get('Description', '')
            merchant_name = extract_merchant_name(description)
            category_primary, category_detailed = categorize_transaction(description, amount)

            # Create transaction in Plaid format
            transaction = {
                'transaction_id': str(uuid.uuid4()),
                'account_id': 'greenfi_checking_001',  # Default account
                'amount': amount,
                'iso_currency_code': 'USD',
                'date': formatted_date,
                'authorized_date': formatted_date,
                'pending': pending,
                'merchant_name': merchant_name,
                'category_primary': category_primary,
                'category_detailed': category_detailed,
                'payment_channel': determine_payment_channel(description),
                'transferable_amount': 0,
                'transfer_flag': 0,
                'notes': description
            }

            transactions.append(transaction)

    return transactions


def extract_merchant_name(description: str) -> str:
    """Extract merchant name from transaction description.

    Args:
        description: Raw transaction description

    Returns:
        Cleaned merchant name
    """
    # Remove common prefixes
    prefixes_to_remove = [
        'ACH PAYPAL, INST XFER , ',
        'ACH PAYPAL, TRANSFER',
        'ACH PAYPAL, INST XFER ',
        'ACH ',
        'Paypal ',
        'Pp ',
        'Ach Paypal Inst Xfer ',
        'Ach Paypal Transfer',
    ]

    cleaned = description
    for prefix in prefixes_to_remove:
        if cleaned.startswith(prefix):
            cleaned = cleaned[len(prefix):]
            break

    # Extract first significant word/phrase
    if ',' in cleaned:
        cleaned = cleaned.split(',')[0]

    return cleaned.strip()


def categorize_transaction(description: str, amount: float) -> tuple:
    """Categorize transaction based on description and amount.

    Args:
        description: Transaction description
        amount: Transaction amount (negative for expenses, positive for income)

    Returns:
        Tuple of (primary_category, detailed_category)
    """
    desc_lower = description.lower()

    # Income categories
    if amount > 0:
        if 'paypal' in desc_lower or 'transfer' in desc_lower:
            return ('INCOME', 'INCOME_WAGES')
        if 'deposit' in desc_lower:
            return ('INCOME', 'INCOME_OTHER_INCOME')
        if 'schwab' in desc_lower or 'klarna' in desc_lower:
            return ('TRANSFER_IN', 'TRANSFER_IN_ACCOUNT_TRANSFER')
        return ('INCOME', 'INCOME_OTHER_INCOME')

    # Expense categories
    if 'doordash' in desc_lower or 'uber' in desc_lower:
        return ('FOOD_AND_DRINK', 'FOOD_AND_DRINK_RESTAURANT')

    if 'amazon' in desc_lower:
        if 'grocery' in desc_lower or 'onemed' in desc_lower:
            return ('GENERAL_MERCHANDISE', 'GENERAL_MERCHANDISE_ONLINE_MARKETPLACES')
        return ('GENERAL_MERCHANDISE', 'GENERAL_MERCHANDISE_ONLINE_MARKETPLACES')

    if 'walgreens' in desc_lower or 'walmart' in desc_lower or 'costco' in desc_lower:
        return ('GENERAL_MERCHANDISE', 'GENERAL_MERCHANDISE_SUPERSTORES')

    if 'circle k' in desc_lower:
        return ('TRANSPORTATION', 'TRANSPORTATION_GAS')

    if 'google' in desc_lower or 'microsoft' in desc_lower or 'claude' in desc_lower or 'github' in desc_lower:
        return ('GENERAL_SERVICES', 'GENERAL_SERVICES_SUBSCRIPTION_SERVICES')

    if 'venmo' in desc_lower or 'cash app' in desc_lower:
        return ('TRANSFER_OUT', 'TRANSFER_OUT_ACCOUNT_TRANSFER')

    if 'atm' in desc_lower:
        return ('BANK_FEES', 'BANK_FEES_ATM')

    if '401k' in desc_lower or 'beagle' in desc_lower:
        return ('LOAN_PAYMENTS', 'LOAN_PAYMENTS_OTHER_PAYMENT')

    if 'studio 6' in desc_lower or 'hotel' in desc_lower:
        return ('TRAVEL', 'TRAVEL_LODGING')

    if 'lyft' in desc_lower or 'uber trip' in desc_lower:
        return ('TRANSPORTATION', 'TRANSPORTATION_TAXIS_AND_RIDE_SHARES')

    if 'medium' in desc_lower or 'perplexity' in desc_lower or 'elevenlabs' in desc_lower:
        return ('GENERAL_SERVICES', 'GENERAL_SERVICES_SUBSCRIPTION_SERVICES')

    if 'klarna' in desc_lower:
        return ('LOAN_PAYMENTS', 'LOAN_PAYMENTS_CREDIT_CARD_PAYMENT')

    if 'travelingmailbox' in desc_lower:
        return ('RENT_AND_UTILITIES', 'RENT_AND_UTILITIES_OTHER_UTILITIES')

    if 'greenfi' in desc_lower and 'savings' in desc_lower:
        return ('TRANSFER_OUT', 'TRANSFER_OUT_SAVINGS')

    # Default category
    return ('GENERAL_MERCHANDISE', 'GENERAL_MERCHANDISE_OTHER_GENERAL_MERCHANDISE')


def determine_payment_channel(description: str) -> str:
    """Determine payment channel from description.

    Args:
        description: Transaction description

    Returns:
        Payment channel (online, in store, other)
    """
    desc_lower = description.lower()

    if any(keyword in desc_lower for keyword in ['amazon', '.com', 'paypal', 'ach', 'online']):
        return 'online'

    if any(keyword in desc_lower for keyword in ['store', 'walgreens', 'walmart', 'costco', 'circle k']):
        return 'in store'

    return 'other'


def import_transactions_to_db(transactions: list, db_path: str = "budget_data.db"):
    """Import transactions into SQLite database.

    Args:
        transactions: List of transaction dictionaries
        db_path: Path to the database file
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    inserted_count = 0
    skipped_count = 0

    for txn in transactions:
        try:
            cursor.execute("""
                INSERT INTO transactions (
                    transaction_id, account_id, amount, iso_currency_code,
                    date, authorized_date, pending, merchant_name,
                    category_primary, category_detailed, payment_channel,
                    transferable_amount, transfer_flag, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                txn['transaction_id'],
                txn['account_id'],
                txn['amount'],
                txn['iso_currency_code'],
                txn['date'],
                txn['authorized_date'],
                txn['pending'],
                txn['merchant_name'],
                txn['category_primary'],
                txn['category_detailed'],
                txn['payment_channel'],
                txn['transferable_amount'],
                txn['transfer_flag'],
                txn['notes']
            ))
            inserted_count += 1
        except sqlite3.IntegrityError as e:
            print(f"Skipping duplicate transaction: {txn.get('merchant_name')} on {txn.get('date')}")
            skipped_count += 1
        except Exception as e:
            print(f"Error inserting transaction: {e}")
            skipped_count += 1

    conn.commit()
    conn.close()

    print(f"\nImport complete:")
    print(f"  Inserted: {inserted_count} transactions")
    print(f"  Skipped: {skipped_count} transactions")


if __name__ == "__main__":
    csv_file = "transaction_data.csv"

    print(f"Parsing {csv_file}...")
    transactions = parse_bank_csv_to_plaid_format(csv_file)
    print(f"Parsed {len(transactions)} transactions")

    print("\nImporting to database...")
    import_transactions_to_db(transactions)

    print("\nDone!")
