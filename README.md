# Budget App

A cash flow management system for tracking budget data from Excel spreadsheets.

## Features

- Load and parse budget data from Excel files
- Track balance and total income
- Monitor 30-day income and expense trends
- Calculate average daily income and expenses
- Query data by date ranges
- Generate summary reports

## Files

- `cash_flow.py`: CashFlow class for managing budget data
- `budget.xlsx`: Excel spreadsheet containing budget transactions

## Usage

```python
from cash_flow import CashFlow

# Initialize with Excel file
cf = CashFlow("budget.xlsx")

# Get current balance
balance = cf.get_balance()

# Get summary of all metrics
summary = cf.get_summary()

# Get data for specific date range
from datetime import datetime
start = datetime(2025, 7, 1)
end = datetime(2025, 7, 31)
data = cf.get_data_by_date_range(start, end)
```

## Requirements

- Python 3.x
- pandas
- openpyxl (for Excel file reading)

## Links

raydebra.gumroad.com
