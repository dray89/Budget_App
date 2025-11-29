from typing import Dict, Any
from welcome import GettingStarted
from eula import Eula
from dashboard import Dashboard
from income import Income
from expenses import Expenses
from plaid_view import PlaidView
from cash_flow import CashFlow
from mock_data_source import MockDataSource

class ViewManager:
    """Manages switching between different views (screens) in the app."""

    def __init__(self, background, data_source=None):
        """Set up all the different screens the user can see.

        Parameters
        ----------
        background : Background
            The shared background instance for text cutout effects.
        data_source : MockDataSource or PlaidClient
            Data source for transactions and accounts (defaults to MockDataSource)
        """
        self.background = background
        self.data_source = data_source or MockDataSource()
        self.cash_flow = CashFlow()
        self.data = None
        # Create all view instances (pass background to each)
        self.view_classes: Dict[str, Any] = {
            'Welcome': GettingStarted,
            'Dashboard': Dashboard,
            'Income': Income,
            'Expenses': Expenses,
            'Plaid': PlaidView,
            'Eula': Eula
        }

        # Start with Welcome screen
        self.current_view_name: str = 'Welcome'
        self.views: Dict[str, Any] = {}


    def get_view_data(self, view_name: str) -> Any:
        """Get data for a specific view from the data source.

        Parameters
        ----------
        view_name : str
            Name of the view to get data for

        Returns
        -------
        Any
            Data appropriate for the view
        """
        if view_name == 'Dashboard':
            # Get all transactions and calculate metrics
            transactions = self.data_source.get_all_transactions()
            return self.cash_flow.calculate_summary(transactions)
        elif view_name == 'Transactions':
            # Get recent transactions
            return self.data_source.get_transactions(days=90)
        elif view_name == 'Expenses':
            # Get actual expenses (negative amounts) and planned expenses
            all_transactions = self.data_source.get_transactions(days=90)
            actual_expenses = [t for t in all_transactions if t.get('amount', 0) < 0]
            return {
                'actual': actual_expenses,
                'planned': []  # TODO: Add planned expenses from database
            }
        elif view_name == 'Income':
            # Get actual income (positive amounts) and scheduled income
            all_transactions = self.data_source.get_transactions(days=90)
            actual_income = [t for t in all_transactions if t.get('amount', 0) > 0]
            return {
                'actual': actual_income,
                'scheduled': []  # TODO: Add scheduled income from database
            }
        elif view_name == 'Plaid':
            # Get connected accounts and status
            return {
                'accounts': self.data_source.get_accounts(),
                'status': ''
            }
        return None

    def switch_to(self, view_name: str) -> None:
        """Change which screen is showing.

        Parameters
        ----------
        view_name : str
            Name of the screen to show.
        """
        if self.current_view_name in self.views:
            self.data = self.views[self.current_view_name].get_data()

        if view_name in self.view_classes:
            # Get fresh data from data source for the view
            view_data = self.get_view_data(view_name)
            self.views[view_name] = self.view_classes[view_name](data=view_data, background=self.background)
            self.current_view_name = view_name

    def get_current_view(self) -> Any:
        """Get the screen that's currently showing.

        Returns
        -------
        Any
            The current view object.
        """
        if self.current_view_name not in self.views:
            view_data = self.get_view_data(self.current_view_name)
            self.views[self.current_view_name] = self.view_classes[self.current_view_name](data=view_data, background=self.background)

        return self.views[self.current_view_name]
