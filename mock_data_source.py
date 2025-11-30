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
        self.planned_expenses = pd.DataFrame(self.planned_expense_repo.get_all(active_only=True))

    def read_excel(self, filepath, sheet_name):
        return pd.read_excel(filepath, sheet_name=sheet_name).to_dict()


    def income(self, transfer_flag='transfer ', amount_transferable='amount Transferable '):
        """Get income transactions (rows with transfer flags set).

        Column C represents total income earned between transfer periods.
        Only return rows where transfer flag is set.

        Returns:
            DataFrame with income data
        """

        combined_df = self.get_data(["Date Available ", "Work Date", amount_transferable, transfer_flag])
        combined_df["description"] = np.array(["placeholder" for x in range(0,889)])
        combined_df["name"] = np.array(["placeholder" for x in range(0,889)])

        # Filter rows where transfer flag is set
        combined_df = combined_df[combined_df['transfer '].notnull()]
        return combined_df

    def get_data(self, columns):
        combined_df=self.to_dataframe()
        combined_df = self.filter_df_by_columns(combined_df, columns)
        return combined_df 

    def filter_df_by_columns(self, dataframe, columns):
        return dataframe[columns]

    def to_dataframe(self):
        return pd.DataFrame(self.combined)

    def expenses(self, location="Total "):
        """Get expenses from combined sheet.

        Returns:
            DataFrame with expense data
        """
        df = self.get_data(["Date Available ", "Total "])
        df["description"] = np.array(["placeholder"]*889)
        df["name"] = np.array(["placeholder"]*889)

        return df

