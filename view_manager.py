from typing import Dict, Any
from welcome import GettingStarted
from eula import Eula
from dashboard import Dashboard
from transactions import Transactions
from plaid_view import PlaidView

class ViewManager:
    """Manages switching between different views (screens) in the app."""

    def __init__(self, background):
        """Set up all the different screens the user can see.

        Parameters
        ----------
        background : Background
            The shared background instance for text cutout effects.
        """
        self.background = background
        self.data = None
        # Create all view instances (pass background to each)
        self.view_classes: Dict[str, Any] = {
            'Welcome': GettingStarted,
            'Dashboard': Dashboard,
            'Transactions': Transactions,
            'Plaid': PlaidView,
            'Eula': Eula
        }

        # Start with Welcome screen
        self.current_view_name: str = 'Welcome'
        self.views: Dict[str, Any] = {}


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
            self.views[view_name] = self.view_classes[view_name](data=self.data, background=self.background)
            self.current_view_name = view_name

    def get_current_view(self) -> Any:
        """Get the screen that's currently showing.

        Returns
        -------
        Any
            The current view object.
        """
        if self.current_view_name not in self.views:
            self.views[self.current_view_name] = self.view_classes[self.current_view_name](data=self.data, background=self.background)

        return self.views[self.current_view_name]
