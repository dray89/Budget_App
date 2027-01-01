# Spend-a-holic

<img width="1018" height="798" alt="Screenshot 2027-01-01 135528" src="https://github.com/user-attachments/assets/2213e7e9-96da-42fc-ae78-0318420d028c" />

<img width="1017" height="800" alt="Screenshot 2027-01-01 140145" src="https://github.com/user-attachments/assets/039b5fec-9d14-4b98-9294-bc8e0144fb57" />
<img width="1021" height="792" alt="Screenshot 2027-01-01 140108" src="https://github.com/user-attachments/assets/e280f26e-a26e-4ab7-9988-ab858f6ffc9c" />

A desktop cash flow management and balance-forecasting application built with Python, OpenGL/GLFW, SQLite, and Plaid API integration.

Spend-aholic focuses on **balance awareness**—tracking actual transactions, recurring planned entries, and projected balances over time so you can see what's coming and avoid overdraws or missed payments.

## Features

- **Cash Flow Dashboard** (`dashboard.py`, `balance_graph.py`, `cash_flow.py`): Calculates current balance, income, expenses, next-30-day projections, year-to-date totals, and balance-over-time graphs.
- **Transaction & Category Editors** (`transaction_editor.py`, `expense_category_editor.py`, `income_category_editor.py`, `transfer_category_editor.py`): Browse, filter, edit, categorize, and delete expenses, income, and transfers organized by date or merchant.
- **Planned Transactions** (`transaction_form_base.py`, `planned_transaction_repository.py`): Add and manage recurring planned income, expenses, and transfers stored separately from actual bank transactions.
- **Bulk Transaction Entry** (`bulk_transaction_entry.py`): Enter multiple transactions in one view.
- **CSV Upload** (`upload_view.py`): Import bank transaction CSV files directly into the SQLite database. Required columns: `merchant_name`, `date`, `amount`, `category_primary`.
- **Plaid Integration** (`plaid_client.py`, `plaid_link_manager.py`, `plaid_view.py`, `pull_plaid_data.py`): REST client with standard-library `urllib.request` fallback (when `requests` isn't installed), browser-based Plaid Link manager, and sandbox pull script.

## Navigation Views

The left sidebar (`menu.py`) maps to these screens via `view_manager.py`:

| Menu Item | View Module | Purpose |
| --- | --- | --- |
| Welcome | `welcome.py` | Getting started / landing screen |
| Expenses | `expense_category_editor.py` | View, categorize, edit, and delete expenses |
| Income | `income_category_editor.py` | View, categorize, edit, and delete income |
| Transfers | `transfer_category_editor.py` | View, categorize, edit, and delete transfers |
| Dashboard | `dashboard.py` | Balance, cash flow metrics, and graph view |
| Add Planned | `transaction_form_base.py` | Add planned income, expenses, or transfers |
| Plaid | `plaid_view.py` | Manage connected bank accounts via Plaid |
| Upload | `upload_view.py` | Import CSV transactions into SQLite |
| Contact | `menu.py` | Opens a pre-filled support email |

## Requirements

- Python 3.x (Windows desktop environment)
- Dependencies listed in `requirements.txt` (`glfw`, `PyOpenGL`, `pandas`, `numpy`, `pillow`, `matplotlib`, `PySide6`)
- Standard-library modules used by the app include `sqlite3`, `tkinter`, `urllib`, `http.server`, `threading`, and `webbrowser`
- Optional: `requests` (used by `plaid_client.py` if installed; otherwise falls back to `urllib.request`) and `plaid-python` (for `pull_plaid_data.py`)

## Getting Started

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The window defaults to `1024x768` with a `160px` sidebar (`view_constants.py`).

### 3. Databases

By default, `MockDataSource` (`mock_data_source.py`) stores runtime SQLite databases in Windows AppData:

- `%APPDATA%\budget_app\from_plaid.db` — actual imported transactions, counterparties, user transaction metadata, and merchant categories
- `%APPDATA%\budget_app\user_added_transactions.db` — user-created planned transactions and tags

To initialize a standalone local schema (`budget_data.db`) or run legacy CSV imports:

```bash
python create_database.py
python import_transactions.py
```

### 4. Plaid Configuration

`plaid_link_manager.py` and `pull_plaid_data.py` read credentials from environment variables:

| Variable | Required | Notes |
| --- | --- | --- |
| `PLAID_CLIENT_ID` | Yes | Your Plaid client ID |
| `PLAID_CODE` or `PLAID_SECRET` | Yes | Your Plaid secret key (`PLAID_SECRET` is checked first in `PlaidLinkManager`) |
| `PLAID_ENV` | No | `SANDBOX` (default), `DEVELOPMENT`, or `PRODUCTION` |
| `PLAID_SANDBOX_ACCESS_TOKEN` | Only for `pull_plaid_data.py` | Existing sandbox access token for pulling sample JSON data |

> **Current status:** `plaid_view.py` is wired to `PlaidLinkManager` (`plaid_link_manager.py`), and `plaid_client.py` includes a `urllib.request` fallback and JSON error reporting.

#### Using `PlaidClient` Directly

```python
from plaid_client import PlaidClient, PlaidEnvironment, PlaidProduct, PlaidCountryCode

plaid = PlaidClient(
    client_id="your_client_id",
    secret="your_secret",
    environment=PlaidEnvironment.SANDBOX,
)

link_token = plaid.create_link_token(
    user_id="budget_app_local_user",
    products=[PlaidProduct.TRANSACTIONS],
    country_codes=[PlaidCountryCode.US],
)

token_response = plaid.exchange_public_token("public_token_from_link")
access_token = token_response["access_token"]

accounts = plaid.get_accounts(access_token)
balances = plaid.get_balance(access_token)
transactions = plaid.get_recent_transactions(access_token, days=30)
```

## Project Structure

### Entry Point & App Shell
- `app.py` — Main application coordinator, GLFW loop, scissor clipping, scrolling, and input routing
- `view_manager.py` — View enum and screen switching
- `view_constants.py` — Window size, card layout, shadow colors, and font constants
- `menu.py` — Left navigation sidebar
- `async_logger.py` — Background queue-based file logger

### Data, Repositories & Business Logic
- `cash_flow.py` — Balance, income, expense, transfer, and forecast calculations
- `mock_data_source.py` — Loads transactions and planned entries from AppData SQLite databases
- `transaction_repository.py` — SQLite access for actual transactions
- `planned_transaction_repository.py` — SQLite repository for recurring planned transactions
- `column_names.py` — Shared database column and category enums
- `time_series.py` — Time series view/helpers

### Plaid Integration
- `plaid_client.py` — Plaid REST API client with `requests` / `urllib.request` support
- `plaid_link_manager.py` — Background-thread Plaid Link flow using a local callback server and system browser
- `plaid_view.py` — Connected bank accounts UI screen
- `pull_plaid_data.py` — Utility script to pull sample Sandbox transactions to `plaid_structure_sample.json`

### UI Rendering & Views
- `gl_wrapper.py`, `glfw_wrapper.py`, `gui.py` — OpenGL/GLFW window and drawing wrappers
- `background.py`, `helpers.py`, `icon.py`, `render_text.py` — Rendering utilities, textures, and text layout
- `dropdown.py`, `textbox.py`, `scrollbar.py`, `selectable_list.py`, `graph.py` — Reusable UI widgets
- `dashboard.py`, `balance_graph.py` — Dashboard metrics and balance graph
- `transaction_editor.py`, `expense_category_editor.py`, `income_category_editor.py`, `transfer_category_editor.py` — Transaction and category editors
- `transaction_form_base.py`, `add_planned_expense.py`, `add_planned_income.py`, `add_planned_transfer.py` — Planned transaction entry forms
- `bulk_transaction_entry.py` — Bulk transaction entry view
- `upload_view.py` — CSV upload view
- `welcome.py`, `eula.py` — Welcome and EULA screens
- `Assets/` — Images, icons, and visual assets (`create_placeholders.py` regenerates placeholder assets)

### Scripts & Data Utilities
- `create_database.py` — Creates a SQLite database with the Plaid-compatible schema
- `import_transactions.py` — Legacy CSV importer into the Plaid-compatible schema
- `import_new_transactions.py` — Additional transaction import script
- `verify_db.py` — Database verification script

## Development Notes

- See `app_plan.md` and `todo.md` for architecture notes and task tracking.
- Regenerate placeholder sidebar/UI assets if needed with:

```bash
python create_placeholders.py
```

## Links

- `raydebra.gumroad.com`
