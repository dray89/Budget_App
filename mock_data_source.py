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
        """
        amount_dict = self.combined.get(amount_transferable, {})
        flag_dict = self.combined.get(transfer_flag, {})

        if not len(amount_dict) == len(flag_dict):
            print("ERROR") #debug 

        filtered = [amount_dict.get(idx) for idx in flag_dict if pd.notna(flag_dict.get(idx))]
        return np.array(filtered)


    def expenses(self, location="Total"):
        return np.array(list(self.combined.get(location, {}).values()))



