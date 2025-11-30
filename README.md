# Spend-aholic

A cash flow management application with Plaid API integration and modern UI.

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

### Core Logic
- `cash_flow.py`: CashFlow class with calculation functions
- `plaid_client.py`: PlaidClient class for Plaid API integration
- `mock_data_source.py`: MockDataSource for testing with Excel data
- `planned_expense_repository.py`: SQLite repository for user-entered planned expenses
- `budget.xlsx`: Sample budget spreadsheet

### UI Components
- `view_constants.py`: UI constants and configuration
- `view_manager.py`: View management system
- `background.py`: Background rendering
- `gl_wrapper.py`: OpenGL wrapper utilities
- `glfw_wrapper.py`: GLFW window wrapper
- `gui.py`: GUI components
- `icon.py`: Application icon handling
- `render_text.py`: Text rendering system
- `scrollbar.py`: Scrollbar component
- `welcome.py`: Welcome screen view
- `menu.py`: Sidebar menu navigation
- `eula.py`: End User License Agreement view
- `dashboard.py`: Dashboard view (to be restructured to Cash Flow)
- `transactions.py`: Transactions view (to be split into Expenses/Income)
- `plaid_view.py`: Plaid connection view (to be moved to Settings)
- `helpers.py`: Helper utilities
- `Assets/`: UI assets directory
- `create_placeholders.py`: Script to generate placeholder images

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

### Planned Expense Repository

```python
from planned_expense_repository import PlannedExpenseRepository, Recurrence

# Initialize repository (uses AppData by default)
repo = PlannedExpenseRepository()

# Create a planned expense
expense_id = repo.create(
    description="Netflix Subscription",
    amount=15.99,
    category="Entertainment",
    recurrence=Recurrence.MONTHLY.value,
    start_date="2025-01-01",
    tags=["streaming", "subscription"]
)

# Update an expense
repo.update(expense_id, amount=17.99)

# Get all active expenses
expenses = repo.get_all(active_only=True)

# Generate occurrences for date range
occurrences = repo.generate_occurrences("2025-01-01", "2025-12-31")

# Add/remove tags
repo.add_tag(expense_id, "entertainment")
repo.remove_tag(expense_id, "subscription")

# Soft delete
repo.delete(expense_id)
```

## Requirements

- Python 3.x
- requests
- Pillow (for placeholder image generation)
- PyOpenGL
- glfw
- pandas (for Excel data reading)
- numpy (for data arrays)
- openpyxl (for Excel file support)

## Development

### Generating Placeholder Images

To regenerate placeholder images for new views:

```bash
python create_placeholders.py
```

This creates temporary sidebar text and icon images in the `Assets/` directory. Replace these with final branded assets when ready.

### App Structure

See `app_plan.md` for detailed architecture and feature specifications.
See `todo.md` for current development tasks.

## Links

raydebra.gumroad.com
