from datetime import datetime, timedelta
from typing import List, Dict, Optional


class CashFlow:
    """Calculation functions for budget app cash flow metrics."""

    def __init__(self):
        """Initialize CashFlow calculator."""
        self.date = datetime.now()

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

    def calculate_summary(self, transactions: List[Dict], days = 30) -> Dict[str, float]:
        """Calculate summary of all cash flow metrics.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys

        Returns:
            Dictionary with all calculated metrics
        """
        balance = self.calculate_balance(transactions)
        return {
            'balance': balance,
            'total_income': self.calculate_total_income(transactions),
            'total_expenses': self.calculate_total_expenses(transactions),
            'income_last_30': self.calculate_income_last_n_days(transactions, days),
            'expense_last_30': self.calculate_expense_last_n_days(transactions, days),
            'net_last_30': self.calculate_net_last_n_days(transactions, days),
            'avg_daily_income': self.calculate_average_daily_income(transactions, days),
            'avg_daily_expense': self.calculate_average_daily_expense(transactions, days),
            'amount_transferable': self.calculate_amount_transferable(balance)
        }
