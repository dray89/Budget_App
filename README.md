# Budget App

A cash flow calculation system for budget applications with Plaid API integration.

## Features

- Calculate balance from transactions
- Calculate total income and expenses
- Monitor 30-day income and expense trends
- Calculate average daily income and expenses
- Calculate amount transferable
- Calculate running totals
- Generate summary reports
- Connect to Plaid API for bank transactions
- Manage Plaid Link tokens and access tokens
- Retrieve account balances and transaction data

## Files

- `cash_flow.py`: CashFlow class with calculation functions
- `plaid_client.py`: PlaidClient class for Plaid API integration
- `budget.xlsx`: Sample budget spreadsheet

## Usage

### CashFlow Calculations

```python
from cash_flow import CashFlow
from datetime import datetime

# Initialize calculator
cf = CashFlow()

# Transaction format: list of dicts with 'amount' and 'date' keys
transactions = [
    {'amount': 100.0, 'date': datetime(2025, 7, 1)},
    {'amount': -50.0, 'date': datetime(2025, 7, 2)},
    {'amount': 200.0, 'date': datetime(2025, 7, 15)}
]

# Calculate balance
balance = cf.calculate_balance(transactions)

# Calculate income last 30 days
income = cf.calculate_income_last_n_days(transactions, 30)

# Get summary of all metrics
summary = cf.calculate_summary(transactions)
```

### Plaid API Integration

```python
from plaid_client import PlaidClient, PlaidEnvironment, PlaidProduct, PlaidCountryCode
from datetime import datetime

# Initialize Plaid client
plaid = PlaidClient(
    client_id="your_client_id",
    secret="your_secret",
    environment=PlaidEnvironment.SANDBOX
)

# Create link token
link_token_response = plaid.create_link_token(
    user_id="user123",
    products=[PlaidProduct.TRANSACTIONS],
    country_codes=[PlaidCountryCode.US]
)

# Exchange public token for access token
token_response = plaid.exchange_public_token("public_token_from_link")
access_token = token_response['access_token']

# Get account balances
balances = plaid.get_balance(access_token)

# Get recent transactions
transactions = plaid.get_recent_transactions(access_token, days=30)
```

## Requirements

- Python 3.x
- requests

## Links

raydebra.gumroad.com
