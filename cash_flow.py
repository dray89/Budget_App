from datetime import datetime
from typing import Optional
from pathlib import Path
import pandas as pd


class CashFlow:
    """Manages cash flow data from budget spreadsheet."""

    def __init__(self, excel_file: str = "budget.xlsx"):
        """Initialize CashFlow with data from Excel file.

        Args:
            excel_file: Path to the Excel budget file
        """
        self.excel_file = Path(excel_file)
        self.data = None
        self.load_data()

    def load_data(self) -> None:
        """Load data from Excel file into dataframe."""
        try:
            self.data = pd.read_excel(self.excel_file)
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Excel file not found: {self.excel_file}") from e
        except Exception as e:
            raise Exception(f"Error loading Excel file: {e}") from e

    def get_balance(self) -> Optional[float]:
        """Get the most recent balance.

        Returns:
            Current balance or None if no data
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['balance'].iloc[-1]

    def get_total_income(self) -> Optional[float]:
        """Get the most recent total income.

        Returns:
            Total income or None if no data
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['total_income'].iloc[-1]

    def get_income_last_30(self) -> Optional[float]:
        """Get income from last 30 days.

        Returns:
            Income from last 30 days or None if no data
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['Income Last 30'].iloc[-1]

    def get_expense_last_30(self) -> Optional[float]:
        """Get expenses from last 30 days.

        Returns:
            Expenses from last 30 days or None if no data
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['Expense Last 30'].iloc[-1]

    def get_average_daily_income(self) -> Optional[float]:
        """Get average daily income.

        Returns:
            Average daily income or None if no data
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['Average Daily Income'].iloc[-1]

    def get_average_daily_expense(self) -> Optional[float]:
        """Get average daily expense.

        Returns:
            Average daily expense or None if no data
        """
        if self.data is None or self.data.empty:
            return None
        return self.data['Average Daily Expense '].iloc[-1]

    def get_data_by_date_range(self, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Get data within a specific date range.

        Args:
            start_date: Start date for filtering
            end_date: End date for filtering

        Returns:
            Filtered dataframe
        """
        if self.data is None or self.data.empty:
            return pd.DataFrame()

        # Convert Date Available column to datetime if not already
        date_col = pd.to_datetime(self.data['Date Available '])
        mask = (date_col >= start_date) & (date_col <= end_date)
        return self.data[mask]

    def get_summary(self) -> dict:
        """Get summary of current cash flow metrics.

        Returns:
            Dictionary with key metrics
        """
        return {
            'balance': self.get_balance(),
            'total_income': self.get_total_income(),
            'income_last_30': self.get_income_last_30(),
            'expense_last_30': self.get_expense_last_30(),
            'avg_daily_income': self.get_average_daily_income(),
            'avg_daily_expense': self.get_average_daily_expense()
        }
