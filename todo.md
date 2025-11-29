# Spend-aholic Development TODO

## Completed Tasks
- [x] Review and update app.py for budget app context
- [x] Update welcome.py view for budget app
- [x] Update menu.py view for budget app navigation
- [x] Update eula.py for budget app terms
- [x] Create initial dashboard view (needs restructuring to cash flow view)
- [x] Create initial transactions view (needs splitting into expenses/income)
- [x] Create initial Plaid connection view (needs moving to settings)
- [x] Initial view_manager.py update

## New App Structure Tasks

### Core Views
- [ ] Create Expenses view with actual and planned expenses
  - [ ] Display actual debit transactions
  - [ ] Add/edit/delete planned expenses
  - [ ] Implement recurring expense patterns
  - [ ] Build matching system UI
- [ ] Create Income view with actual and scheduled income
  - [ ] Display actual deposit transactions
  - [ ] Add/edit/delete scheduled income
  - [ ] Implement recurring income patterns
  - [ ] Build matching system UI
- [ ] Restructure Dashboard to Cash Flow view
  - [ ] Current balance and net cash flow display
  - [ ] Period selector (week/month/year)
  - [ ] Temporary "what-if" planning mode
  - [ ] Projected balance calculations
- [ ] Create Settings view
  - [ ] Move Plaid connection management here
  - [ ] Connected accounts list with sync controls
  - [ ] App preferences
  - [ ] Data export options

### Backend Integration
- [ ] Build transaction matching system
  - [ ] Auto-match logic (amount, date, description)
  - [ ] Manual matching interface
  - [ ] Variance tracking
- [ ] Extend cash_flow.py for new features
  - [ ] Projected balance with planned/scheduled items
  - [ ] Cash flow trends
  - [ ] Temporary planning calculations
- [ ] Integrate plaid_client.py with Settings view
  - [ ] Account connection flow
  - [ ] Transaction sync
  - [ ] Balance updates
- [ ] Create data persistence layer
  - [ ] Store planned/scheduled transactions
  - [ ] Store account connections
  - [ ] Store matching relationships

### UI/UX
- [ ] Update menu.py sidebar with new navigation
  - [ ] Expenses, Income, Cash Flow, Settings
- [ ] Update view_manager.py for new view structure
- [ ] Replace Tide Sort assets with budget app specific graphics
  - [ ] Sidebar text images for new views
  - [ ] Icons for expense/income/cash flow
  - [ ] App icon/branding

### Testing
- [ ] Test app launches and renders correctly
- [ ] Test transaction matching system
- [ ] Test recurring transaction patterns
- [ ] Test Plaid integration flow
- [ ] Test cash flow projections
