# Spreadsheet Data Model

## Column Definitions

| Column | Name | Description | Type |
|--------|------|-------------|------|
| A | Date Available | Date income is available to transfer | Date |
| B | Trans Day | Day of week for date in column A | String |
| C | Amount | Income earned on work date (column D) that becomes available on date A | Float |
| D | Work Date | The actual date the work was performed | Date |
| E | Total (Expenses) | Sum of expenses on the date in column A | Float |
| F | Balance | Account balance on the date in column A | Float |
| G | Amount Transferable | Amount available to transfer to bank (7 day hold, transfer every 3 days) | Float |
| H | Paid Flag | Match flag for Plaid integration (paid/matched status) | Boolean/String |
| I | Transfer | Amount available to transfer (income from C minus already transferred based on H flag) | Float |
| J | Income Last X | Income for past X days | Float |
| K | Expense Last X | Expenses for past X days | Float |
| L | Flag | Warning flag when expenses > income | Boolean |
| M | Average Daily Income | Rolling average daily income | Float |
| N | Average Daily Expense | Rolling average daily expense | Float |
| O | Total Income | Cumulative total income | Float |

## Business Logic

### Transfer Rules
1. **7-day hold**: Income earned must wait 7 days before becoming transferable
2. **3-day transfer window**: Can only transfer funds every 3 days
3. **Amount Transferable Calculation**:
   - Takes income from 7+ days ago
   - Subtracts already transferred amounts (based on paid flags)
   - Available every 3 days

### Match/Paid Flag Logic
- **Current**: Manual flag indicating payment transferred
- **Future (Plaid)**: Auto-match when bank transaction detected
- **Placeholder**: Create `match_transaction()` function for future Plaid integration

### Warning Flags
- Trigger when `Expense Last X > Income Last X`
- Visual indicator in UI when overspending

## Data Structure for App

```python
class DailyRecord:
    """Represents a single day's financial record."""
    date_available: datetime      # Column A
    trans_day: str                # Column B (day of week)
    amount_earned: float          # Column C (income earned)
    work_date: datetime           # Column D
    expenses_total: float         # Column E
    balance: float                # Column F
    amount_transferable: float    # Column G
    paid_flag: bool               # Column H (to become match flag)
    transfer_amount: float        # Column I
    income_last_x: float          # Column J
    expense_last_x: float         # Column K
    warning_flag: bool            # Column L (expenses > income)
    avg_daily_income: float       # Column M
    avg_daily_expense: float      # Column N
    total_income: float           # Column O
```

## Key Calculations

1. **Balance** (F) = Previous Balance + Amount Earned (C) - Expenses (E)
2. **Amount Transferable** (G) = Sum of income from 7+ days ago that hasn't been transferred
3. **Transfer Amount** (I) = Amount Earned (C) - Already Transferred (based on H flags)
4. **Income Last X** (J) = Sum of Amount Earned (C) for last X days
5. **Expense Last X** (K) = Sum of Expenses (E) for last X days
6. **Warning Flag** (L) = Expense Last X > Income Last X
7. **Average Daily Income** (M) = Income Last X / X
8. **Average Daily Expense** (N) = Expense Last X / X

## Integration with Current App

### Changes Needed

1. **Transactions Model**: Current model tracks individual transactions, but spreadsheet tracks daily summaries
   - Need to reconcile: Should we store daily summaries OR individual transactions that roll up to daily?

2. **Income Tracking**: Spreadsheet separates work date from availability date (7-day hold)
   - Current app doesn't model this delay

3. **Transfer Management**: Spreadsheet tracks transferable amounts and 3-day windows
   - Need new UI for "Transfer Available" feature

### Recommended Approach

**Option 1: Daily Summary Model**
- Store one record per day (matches spreadsheet exactly)
- Aggregate Plaid transactions to daily level
- Simpler to match spreadsheet logic

**Option 2: Hybrid Model**
- Store individual transactions from Plaid
- Calculate daily summaries on-the-fly for display
- More flexible, closer to Plaid data model
- More complex calculations

**Recommendation**: Start with Option 1 (Daily Summary) since it matches your existing spreadsheet workflow.
