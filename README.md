# Budget App

A cash flow calculation system for budget applications.

## Features

- Calculate balance from transactions
- Calculate total income and expenses
- Monitor 30-day income and expense trends
- Calculate average daily income and expenses
- Calculate amount transferable
- Calculate running totals
- Generate summary reports

## Files

- `cash_flow.py`: CashFlow class with calculation functions
- `budget.xlsx`: Sample budget spreadsheet

## Usage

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

## Requirements

- Python 3.x

## Links

raydebra.gumroad.com
