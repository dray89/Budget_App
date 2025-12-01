from enum import Enum


class TableNames(Enum):
    """Database table names."""
    TRANSACTIONS = "transactions"
    COUNTERPARTIES = "counterparties"
    USER_TRANSACTION_DATA = "user_transaction_data"


class DBColumnNames(Enum):
    """Database column names for transactions table."""

    # Identification
    TRANSACTION_ID = "transaction_id"
    ACCOUNT_ID = "account_id"

    # Financial
    AMOUNT = "amount"
    ISO_CURRENCY_CODE = "iso_currency_code"
    UNOFFICIAL_CURRENCY_CODE = "unofficial_currency_code"

    # Temporal
    DATE = "date"
    AUTHORIZED_DATE = "authorized_date"
    DATETIME = "datetime"
    AUTHORIZED_DATETIME = "authorized_datetime"

    # Status
    PENDING = "pending"
    PENDING_TRANSACTION_ID = "pending_transaction_id"

    # Merchant
    MERCHANT_NAME = "merchant_name"
    MERCHANT_ENTITY_ID = "merchant_entity_id"

    # Location
    LOCATION_ADDRESS = "location_address"
    LOCATION_CITY = "location_city"
    LOCATION_REGION = "location_region"
    LOCATION_POSTAL_CODE = "location_postal_code"
    LOCATION_COUNTRY = "location_country"
    LOCATION_LAT = "location_lat"
    LOCATION_LON = "location_lon"
    LOCATION_STORE_NUMBER = "location_store_number"

    # Payment metadata
    PAYMENT_META_REFERENCE_NUMBER = "payment_meta_reference_number"
    PAYMENT_META_PPD_ID = "payment_meta_ppd_id"
    PAYMENT_META_PAYEE = "payment_meta_payee"
    PAYMENT_META_PAYER = "payment_meta_payer"
    PAYMENT_META_PAYMENT_METHOD = "payment_meta_payment_method"
    PAYMENT_META_PAYMENT_PROCESSOR = "payment_meta_payment_processor"

    # Categorization
    CATEGORY_PRIMARY = "category_primary"
    CATEGORY_DETAILED = "category_detailed"
    CATEGORY_CONFIDENCE_LEVEL = "category_confidence_level"

    # Additional
    PAYMENT_CHANNEL = "payment_channel"
    TRANSACTION_CODE = "transaction_code"


class UserDataColumnNames(Enum):
    """User transaction data table column names."""
    TRANSACTION_ID = "transaction_id"
    DESCRIPTION = "description"
    NOTES = "notes"
    TRANSACTION_TYPE = "transaction_type"


class TransactionType(Enum):
    """Transaction type classifications (Plaid primary categories)."""
    INCOME = "income"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"


class IncomeDetailedCategory(Enum):
    """Income detailed categories from Plaid API."""
    INCOME_DIVIDENDS = "INCOME_DIVIDENDS"
    INCOME_INTEREST_EARNED = "INCOME_INTEREST_EARNED"
    INCOME_RETIREMENT_PENSION = "INCOME_RETIREMENT_PENSION"
    INCOME_TAX_REFUND = "INCOME_TAX_REFUND"
    INCOME_UNEMPLOYMENT = "INCOME_UNEMPLOYMENT"
    INCOME_WAGES = "INCOME_WAGES"
    INCOME_OTHER_INCOME = "INCOME_OTHER_INCOME"
    INCOME_REFUND = "INCOME_REFUND"


class ColumnNames(Enum):
    """Column names for data sources (mapped from database to UI-expected format)."""

    # Actual expenses columns
    EXPENSE_AMOUNT = "Total "
    EXPENSE_DESCRIPTION = "description"
    EXPENSE_NAME = "name"
    EXPENSE_DATE = "Date Available "

    # Planned expenses columns
    PLANNED_EXPENSE_AMOUNT = "amount"
    PLANNED_EXPENSE_DESCRIPTION = "What"
    PLANNED_EXPENSE_NAME = "Payee"
    PLANNED_EXPENSE_DATE = "date"

    # Income columns
    INCOME_AMOUNT = "amount Transferable "
    INCOME_DATE_AVAILABLE = "Date Available "
    INCOME_DATE_EARNED = "Work Date"
    INCOME_DESCRIPTION = "description"
    INCOME_NAME = "name"
    INCOME_TRANSFER_FLAG = "transfer "
