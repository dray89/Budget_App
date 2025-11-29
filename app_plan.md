# Spend-aholic App Structure Plan

## Core Views

### 1. Welcome Screen
- App introduction
- Feature highlights
- EULA link

### 2. Expenses View
- **Actual Expenses**: Shows all debit transactions from connected accounts
  - Date, description, amount
  - Category/tags
  - Scrollable list
- **Planned Expenses**: User can plan future expenditures
  - Add planned expense with date, description, amount
  - Mark as recurring (daily/weekly/monthly)
  - Edit/delete planned expenses
- **Matching System**: Match actual transactions to planned expenses
  - Suggest matches based on amount/description
  - Mark as matched/unmatched
  - Show variance (actual vs planned)

### 3. Income View
- **Actual Income**: Shows all deposit transactions from connected accounts
  - Date, description, amount
  - Source/category
  - Scrollable list
- **Scheduled Income**: User can schedule future deposits
  - Add scheduled income with date, description, amount
  - Mark as recurring (weekly/bi-weekly/monthly/etc)
  - Edit/delete scheduled income
- **Matching System**: Match actual deposits to scheduled income
  - Auto-match based on amount/date
  - Show expected vs actual

### 4. Cash Flow View
- **Overview Dashboard**
  - Current balance
  - Net cash flow (income - expenses)
  - Period selector (this week/month/year)
- **Temporary Planning Mode**
  - Add temporary "what-if" expenses
  - Add temporary "what-if" income
  - See projected cash flow with temporary items
  - Clear temporary items without affecting real plans
- **Visual Charts**
  - Cash flow over time
  - Income vs expenses breakdown
  - Projected future balance based on scheduled/planned items

### 5. Settings View
- **Connected Accounts Section**
  - List all connected bank accounts
  - Connect new account via Plaid
  - Disconnect/re-authenticate accounts
  - Last sync time
  - Sync now button
- **App Settings**
  - Default categories
  - Notification preferences
  - Data export options
  - Account management

## Data Structure

### Transaction Object
```python
{
    'id': str,
    'date': datetime,
    'description': str,
    'amount': float,  # Negative for expenses, positive for income
    'type': 'actual' | 'planned' | 'scheduled' | 'temporary',
    'category': str,
    'matched_to': str | None,  # ID of matched planned/scheduled item
    'recurring': bool,
    'recurrence_pattern': str | None,  # 'daily', 'weekly', 'monthly', etc
    'account_id': str | None  # For actual transactions
}
```

### Account Object
```python
{
    'id': str,
    'institution': str,
    'name': str,
    'mask': str,  # Last 4 digits
    'access_token': str,
    'item_id': str,
    'last_sync': datetime,
    'status': 'connected' | 'disconnected' | 'error'
}
```

## Navigation Structure

**Sidebar Menu:**
1. Welcome
2. Expenses
3. Income
4. Cash Flow
5. Settings
6. Contact Support

## Matching System Logic

### Auto-Match Rules
1. **Amount Match**: If actual transaction amount matches planned/scheduled within tolerance (e.g., $0.01)
2. **Date Proximity**: Within X days of scheduled date
3. **Description Similarity**: Fuzzy match on description text
4. **Recurring Pattern**: If both are recurring with same pattern

### Manual Matching
- User can manually link actual transaction to planned/scheduled item
- User can mark transaction as "doesn't match any plan"
- User can split transaction across multiple plans

## Integration Points

### Cash Flow Calculations (cash_flow.py)
- Calculate balance from actual transactions
- Calculate projected balance including planned/scheduled items
- Calculate variance (actual vs planned)
- Calculate cash flow trends

### Plaid Integration (plaid_client.py)
- Connect/disconnect accounts
- Fetch transactions
- Fetch balances
- Handle webhooks for transaction updates

## User Workflow Examples

### Scenario 1: Plan Monthly Bills
1. Go to Expenses view
2. Click "Add Planned Expense"
3. Enter: "Rent - $1500 - Due: 1st of month - Recurring: Monthly"
4. Save
5. When actual rent charge comes through, system auto-matches or prompts user to match

### Scenario 2: Check Cash Flow Impact
1. Go to Cash Flow view
2. Click "What-if Planning"
3. Add temporary expense: "New laptop - $2000 - Next week"
4. See projected balance drop
5. Decide to wait and clear temporary item

### Scenario 3: Schedule Paycheck
1. Go to Income view
2. Click "Schedule Income"
3. Enter: "Paycheck - $3000 - Every 2 weeks - Starting: [date]"
4. Save
5. See upcoming income in cash flow projections
