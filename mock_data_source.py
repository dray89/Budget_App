from datetime import datetime, timedelta
from typing import List, Dict
import random
import pandas as pd
import numpy as np
from planned_expense_repository import PlannedExpenseRepository


class MockDataSource:
    """Mock data source for testing. Matches PlaidClient interface for easy swapping."""

    def __init__(self, filepath="budget.xlsx", sheets=["Income Flow", "Expenses Itemized"]):
        self.filepath = filepath
        self.sheets = sheets
        self.combined = self.read_excel(filepath, sheets[0])
        self.detailed_expenses = self.read_excel(filepath, sheets[1])
        self.planned_expense_repo = PlannedExpenseRepository()
        self.income = self.income()
        self.expenses = self.expenses()
        self.planned_expenses = self.planned_expense_repo.get_all(active_only=True)

    def read_excel(self, filepath, sheet_name):
        return pd.read_excel(filepath, sheet_name=sheet_name).to_dict()


    def income(self, transfer_flag='transfer ', amount_transferable='amount Transferable '):
        """Get income transactions (rows with transfer flags set).

        Column C represents total income earned between transfer periods.
        Only return rows where transfer flag is set.

        Returns:
            DataFrame with income data
        """
        df = pd.DataFrame({
            "date_available": self.combined.get("Date Available"),
            "date_earned": self.combined.get("Work Date"),
            "description": self.combined.get("name"),
            "name": self.combined.get("description"),
            "income": self.combined.get(amount_transferable),
            "transfer_flag": self.combined.get(transfer_flag)
        })

        # Filter rows where transfer flag is set
        df = df[df['transfer_flag'].notna()]
        return df


    def expenses(self, location="Total"):
        """Get expenses from combined sheet.

        Returns:
            DataFrame with expense data
        """
        df = pd.DataFrame({
            "date": self.combined.get("Date Available"),
            "description": self.combined.get("Description"),
            "name": self.combined.get("name"),
            "expenses": self.combined.get(location)
        })
        return df

