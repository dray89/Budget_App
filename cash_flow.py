from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pandas as pd
from column_names import TransactionType
from difflib import SequenceMatcher


class CashFlow:
    """Calculation functions for budget app cash flow metrics."""

    def __init__(self):
        """Initialize CashFlow calculator."""
        self.date = datetime.now()
        self.current_year = self.date.year
        self.fuzzy_match_threshold = 0.8

    def _fuzzy_match_merchant(self, merchant1: str, merchant2: str) -> bool:
        """Check if two merchant names match using fuzzy matching.

        Args:
            merchant1: First merchant name
            merchant2: Second merchant name

        Returns:
            True if merchants match above threshold
        """
        if pd.isna(merchant1) or pd.isna(merchant2):
            return False

        ratio = SequenceMatcher(None, merchant1.lower(), merchant2.lower()).ratio()
        return ratio >= self.fuzzy_match_threshold

    def _merge_user_transaction_types(self, transactions_df: pd.DataFrame, user_data_df: pd.DataFrame,
                                       trans_merchant_col: str, trans_amount_col: str,
                                       user_merchant_col: str, user_amount_col: str,
                                       user_type_col: str, trans_type_col: str) -> pd.DataFrame:
        """Merge user-provided transaction types with transaction data.

        Matches by debit/credit status and fuzzy merchant name match.
        Overwrites transaction_type with user-provided value when match found.

        Args:
            transactions_df: DataFrame with transaction data
            user_data_df: DataFrame with user transaction data
            trans_merchant_col: Merchant column name in transactions_df
            trans_amount_col: Amount column name in transactions_df
            user_merchant_col: Merchant column name in user_data_df
            user_amount_col: Amount column name in user_data_df
            user_type_col: Transaction type column name in user_data_df
            trans_type_col: Transaction type column name in transactions_df to update

        Returns:
            DataFrame with transaction_type updated from user data where matches found
        """
        if transactions_df.empty:
            return transactions_df

        if user_data_df.empty:
            return transactions_df

        result_df = transactions_df.copy()

        # Match each transaction with user data
        for idx, trans_row in result_df.iterrows():
            trans_merchant = trans_row[trans_merchant_col]
            trans_is_positive = trans_row[trans_amount_col] > 0

            # Filter user data by debit/credit status
            status_matches = user_data_df[
                (user_data_df[user_amount_col] > 0) == trans_is_positive
            ]

            # Fuzzy match on merchant name
            for _, user_row in status_matches.iterrows():
                if self._fuzzy_match_merchant(trans_merchant, user_row[user_merchant_col]):
                    result_df.at[idx, trans_type_col] = user_row[user_type_col]
                    break

        return result_df

    def _filter_actual_income(self, income_df: pd.DataFrame, category_primary_col: str) -> pd.DataFrame:
        """Filter to only actual income, excluding transfers and refunds.

        Uses Plaid's category_primary field to filter out TRANSFER_IN and TRANSFER_OUT.

        Args:
            income_df: DataFrame with income transactions
            category_primary_col: Name of Plaid category primary column

        Returns:
            DataFrame with only actual income
        """
        if income_df.empty:
            return income_df

        return income_df[income_df[category_primary_col] == TransactionType.INCOME.value.upper()]

    def calculate_balance(self, income, expenses) -> float:
        """Calculate current balance from transactions.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            Current balance
        """
        return sum(income) - sum(expenses)

    def calculate_total_income(self, income) -> float:
        """Calculate total income from all transactions.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            Total income (sum of positive amounts)
        """
        return sum(income)

    def calculate_total_expenses(self, expenses) -> float:
        """Calculate total expenses from all transactions.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            Total expenses (sum of negative amounts, as positive number)
        """
        return sum(expenses)

    def calculate_income_last_n_days(self, income, days: int = 30) -> float:
        """Calculate income for last N days.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to look back

        Returns:
            Income for last N days
        """
        cutoff_date = self.date - timedelta(days=days)
        recent_transactions = [ income >= cutoff_date]
        return sum(recent_transactions) / days

    def calculate_expense_last_n_days(self, expenses, days: int = 30) -> float:
        """Calculate expenses for last N days.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to look back

        Returns:
            Expenses for last N days (as positive number)
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_transactions = [ expenses <= cutoff_date]
        return sum(recent_transactions) / days

    def calculate_average_daily_income(self, income, days: int = 30) -> float:
        """Calculate average daily income.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to average over

        Returns:
            Average daily income
        """
        income = self.calculate_income_last_n_days(income, days)
        if days > 0:
            return income / days
        else:
            return 0 

    def calculate_average_daily_expense(self, expenses, days: int = 30) -> float:
        """Calculate average daily expense.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to average over

        Returns:
            Average daily expense
        """
        expense = self.calculate_expense_last_n_days(expenses, days)
        return expense / days if days > 0 else 0

    def calculate_net_last_n_days(self, income, expenses, days: int = 30) -> float:
        """Calculate net cash flow for last N days.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to look back

        Returns:
            Net cash flow (income - expenses)
        """
        income = self.calculate_income_last_n_days(income, days)
        expense = self.calculate_expense_last_n_days(expenses, days)
        return income - expense

    def calculate_running_total(self, transactions) -> List[float]:
        """Calculate running total for each transaction.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            List of running totals
        """
        running_total = 0
        totals = []
        for t in transactions:
            running_total += t
            totals.append(running_total)
        return totals

    def calculate_ytd_income(self, income_df: pd.DataFrame, date_col: str, amount_col: str) -> float:
        """Calculate year-to-date income.

        Args:
            income_df: DataFrame with income transactions (should already be filtered to actual income only)
            date_col: Name of date column
            amount_col: Name of amount column

        Returns:
            YTD income
        """
        if income_df.empty:
            return 0.0

        df = income_df.copy()
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        ytd_df = df[df[date_col].dt.year == self.current_year]
        return float(ytd_df[amount_col].sum())

    def calculate_ytd_expenses(self, expenses_df: pd.DataFrame, date_col: str, amount_col: str) -> float:
        """Calculate year-to-date expenses.

        Args:
            expenses_df: DataFrame with expense transactions
            date_col: Name of date column
            amount_col: Name of amount column

        Returns:
            YTD expenses
        """
        if expenses_df.empty:
            return 0.0

        df = expenses_df.copy()
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        ytd_df = df[df[date_col].dt.year == self.current_year]
        return float(ytd_df[amount_col].sum())

    def calculate_ytd_balance(self, income_df: pd.DataFrame, expenses_df: pd.DataFrame,
                               income_date_col: str, income_amount_col: str,
                               expense_date_col: str, expense_amount_col: str) -> float:
        """Calculate year-to-date balance.

        Args:
            income_df: DataFrame with income transactions (positive amounts)
            expenses_df: DataFrame with expense transactions (negative amounts)
            income_date_col: Name of income date column
            income_amount_col: Name of income amount column
            expense_date_col: Name of expense date column
            expense_amount_col: Name of expense amount column

        Returns:
            YTD balance (sum of positive and negative amounts)
        """
        ytd_income = self.calculate_ytd_income(income_df, income_date_col, income_amount_col)
        ytd_expenses = self.calculate_ytd_expenses(expenses_df, expense_date_col, expense_amount_col)
        # Expenses are already negative, so just add them
        return ytd_income + ytd_expenses

    def calculate_last_n_days_income(self, income_df: pd.DataFrame, date_col: str, amount_col: str, days: int = 30) -> float:
        """Calculate income for last N days.

        Args:
            income_df: DataFrame with income transactions
            date_col: Name of date column
            amount_col: Name of amount column
            days: Number of days to look back

        Returns:
            Income for last N days
        """
        if income_df.empty:
            return 0.0

        df = income_df.copy()
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        cutoff_date = self.date - pd.Timedelta(days=days)
        recent_df = df[df[date_col] >= cutoff_date]
        return float(recent_df[amount_col].sum())

    def calculate_last_n_days_expenses(self, expenses_df: pd.DataFrame, date_col: str, amount_col: str, days: int = 30) -> float:
        """Calculate expenses for last N days.

        Args:
            expenses_df: DataFrame with expense transactions
            date_col: Name of date column
            amount_col: Name of amount column
            days: Number of days to look back

        Returns:
            Expenses for last N days
        """
        if expenses_df.empty:
            return 0.0

        df = expenses_df.copy()
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        cutoff_date = self.date - pd.Timedelta(days=days)
        recent_df = df[df[date_col] >= cutoff_date]
        return float(recent_df[amount_col].sum())

    def calculate_avg_daily_income(self, income_df: pd.DataFrame, date_col: str, amount_col: str, days: int = 30) -> float:
        """Calculate average daily income.

        Args:
            income_df: DataFrame with income transactions
            date_col: Name of date column
            amount_col: Name of amount column
            days: Number of days to average over

        Returns:
            Average daily income
        """
        total = self.calculate_last_n_days_income(income_df, date_col, amount_col, days)
        return total / days if days > 0 else 0.0

    def calculate_avg_daily_expense(self, expenses_df: pd.DataFrame, date_col: str, amount_col: str, days: int = 30) -> float:
        """Calculate average daily expense.

        Args:
            expenses_df: DataFrame with expense transactions
            date_col: Name of date column
            amount_col: Name of amount column
            days: Number of days to average over

        Returns:
            Average daily expense
        """
        total = self.calculate_last_n_days_expenses(expenses_df, date_col, amount_col, days)
        return total / days if days > 0 else 0.0

    def calculate_dashboard_metrics(self, income_df: pd.DataFrame, expenses_df: pd.DataFrame,
                                     income_date_col: str, income_amount_col: str,
                                     expense_date_col: str, expense_amount_col: str,
                                     category_primary_col: str = 'category_primary') -> Dict[str, float]:
        """Calculate all dashboard metrics.

        Args:
            income_df: DataFrame with income transactions
            expenses_df: DataFrame with expense transactions
            income_date_col: Name of income date column
            income_amount_col: Name of income amount column
            expense_date_col: Name of expense date column
            expense_amount_col: Name of expense amount column
            category_primary_col: Name of Plaid category primary column

        Returns:
            Dictionary with all dashboard metrics
        """
        # Filter to actual income only (exclude transfers and refunds using Plaid category)
        actual_income_df = self._filter_actual_income(income_df, category_primary_col)

        return {
            'ytd_income': self.calculate_ytd_income(actual_income_df, income_date_col, income_amount_col),
            'ytd_expenses': self.calculate_ytd_expenses(expenses_df, expense_date_col, expense_amount_col),
            'ytd_balance': self.calculate_ytd_balance(actual_income_df, expenses_df, income_date_col, income_amount_col, expense_date_col, expense_amount_col),
            'income_30_days': self.calculate_last_n_days_income(actual_income_df, income_date_col, income_amount_col, 30),
            'expenses_30_days': self.calculate_last_n_days_expenses(expenses_df, expense_date_col, expense_amount_col, 30),
            'avg_daily_income': self.calculate_avg_daily_income(actual_income_df, income_date_col, income_amount_col, 30),
            'avg_daily_expense': self.calculate_avg_daily_expense(expenses_df, expense_date_col, expense_amount_col, 30),
        }
