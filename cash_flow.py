from datetime import datetime, timedelta
from typing import List, Dict, Optional


class CashFlow:
    """Calculation functions for budget app cash flow metrics."""

    def __init__(self):
        """Initialize CashFlow calculator."""
        pass

    def calculate_balance(self, transactions: List[Dict]) -> float:
        """Calculate current balance from transactions.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            Current balance
        """
        return sum(t.get('amount', 0) for t in transactions)

    def calculate_total_income(self, transactions: List[Dict]) -> float:
        """Calculate total income from all transactions.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            Total income (sum of positive amounts)
        """
        return sum(t.get('amount', 0) for t in transactions if t.get('amount', 0) > 0)

    def calculate_total_expenses(self, transactions: List[Dict]) -> float:
        """Calculate total expenses from all transactions.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            Total expenses (sum of negative amounts, as positive number)
        """
        return abs(sum(t.get('amount', 0) for t in transactions if t.get('amount', 0) < 0))

    def calculate_income_last_n_days(self, transactions: List[Dict], days: int = 30) -> float:
        """Calculate income for last N days.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to look back

        Returns:
            Income for last N days
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_transactions = [
            t for t in transactions
            if t.get('date') and t['date'] >= cutoff_date and t.get('amount', 0) > 0
        ]
        return sum(t.get('amount', 0) for t in recent_transactions)

    def calculate_expense_last_n_days(self, transactions: List[Dict], days: int = 30) -> float:
        """Calculate expenses for last N days.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to look back

        Returns:
            Expenses for last N days (as positive number)
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_transactions = [
            t for t in transactions
            if t.get('date') and t['date'] >= cutoff_date and t.get('amount', 0) < 0
        ]
        return abs(sum(t.get('amount', 0) for t in recent_transactions))

    def calculate_average_daily_income(self, transactions: List[Dict], days: int = 30) -> float:
        """Calculate average daily income.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to average over

        Returns:
            Average daily income
        """
        income = self.calculate_income_last_n_days(transactions, days)
        return income / days if days > 0 else 0

    def calculate_average_daily_expense(self, transactions: List[Dict], days: int = 30) -> float:
        """Calculate average daily expense.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to average over

        Returns:
            Average daily expense
        """
        expense = self.calculate_expense_last_n_days(transactions, days)
        return expense / days if days > 0 else 0

    def calculate_net_last_n_days(self, transactions: List[Dict], days: int = 30) -> float:
        """Calculate net cash flow for last N days.

        Args:
            transactions: List of transaction dicts with 'amount' and 'date' keys
            days: Number of days to look back

        Returns:
            Net cash flow (income - expenses)
        """
        income = self.calculate_income_last_n_days(transactions, days)
        expense = self.calculate_expense_last_n_days(transactions, days)
        return income - expense

    def calculate_running_total(self, transactions: List[Dict]) -> List[float]:
        """Calculate running total for each transaction.

        Args:
            transactions: List of transaction dicts with 'amount' key

        Returns:
            List of running totals
        """
        running_total = 0
        totals = []
        for t in transactions:
            running_total += t.get('amount', 0)
            totals.append(running_total)
        return totals

    def calculate_summary(self, transactions: List[Dict]) -> Dict[str, float]:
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
            'income_last_30': self.calculate_income_last_n_days(transactions, 30),
            'expense_last_30': self.calculate_expense_last_n_days(transactions, 30),
            'net_last_30': self.calculate_net_last_n_days(transactions, 30),
            'avg_daily_income': self.calculate_average_daily_income(transactions, 30),
            'avg_daily_expense': self.calculate_average_daily_expense(transactions, 30),
            'amount_transferable': self.calculate_amount_transferable(balance)
        }
