from datetime import datetime, timedelta
from typing import List, Dict
import random


class MockDataSource:
    """Mock data source for testing. Matches PlaidClient interface for easy swapping."""

    def __init__(self):
        """Initialize mock data source with sample data."""
        self.transactions = self._generate_mock_transactions()
        self.accounts = self._generate_mock_accounts()

    def _generate_mock_accounts(self) -> List[Dict]:
        """Generate mock connected accounts."""
        return [
            {
                'id': 'mock_account_1',
                'institution': 'Chase Bank',
                'name': 'Checking',
                'mask': '1234',
                'balance': 2543.67,
                'status': 'connected'
            },
            {
                'id': 'mock_account_2',
                'institution': 'Bank of America',
                'name': 'Savings',
                'mask': '5678',
                'balance': 8932.45,
                'status': 'connected'
            }
        ]

    def _generate_mock_transactions(self) -> List[Dict]:
        """Generate mock transactions for the last 90 days."""
        transactions = []
        base_date = datetime.now()

        # Income transactions
        income_sources = [
            ('Paycheck - ABC Corp', 3200.00),
            ('Freelance Payment', 850.00),
            ('Bonus', 1500.00),
            ('Interest', 12.50)
        ]

        # Expense transactions
        expense_sources = [
            ('Rent Payment', -1850.00),
            ('Grocery Store', -125.00),
            ('Electric Bill', -95.00),
            ('Internet', -79.99),
            ('Gas Station', -45.00),
            ('Restaurant', -35.00),
            ('Coffee Shop', -6.50),
            ('Subscription Service', -14.99),
            ('Phone Bill', -89.00),
            ('Gym Membership', -49.99)
        ]

        # Generate transactions over last 90 days
        for day_offset in range(90):
            current_date = base_date - timedelta(days=day_offset)

            # Add 1-2 income transactions per week (roughly)
            if day_offset % 7 == 0 or day_offset % 14 == 0:
                description, amount = random.choice(income_sources)
                transactions.append({
                    'id': f'income_{day_offset}',
                    'date': current_date,
                    'description': description,
                    'amount': amount,
                    'type': 'actual',
                    'category': 'Income',
                    'account_id': 'mock_account_1'
                })

            # Add 2-5 expense transactions per day
            num_expenses = random.randint(2, 5)
            for i in range(num_expenses):
                description, base_amount = random.choice(expense_sources)
                # Add some variance to amounts
                variance = random.uniform(0.8, 1.2)
                amount = base_amount * variance
                transactions.append({
                    'id': f'expense_{day_offset}_{i}',
                    'date': current_date,
                    'description': description,
                    'amount': amount,
                    'type': 'actual',
                    'category': 'Expense',
                    'account_id': random.choice(['mock_account_1', 'mock_account_2'])
                })

        # Sort by date descending (most recent first)
        transactions.sort(key=lambda x: x['date'], reverse=True)
        return transactions

    def get_accounts(self) -> List[Dict]:
        """Get all connected accounts.

        Returns:
            List of account dictionaries
        """
        return self.accounts

    def get_transactions(self, days: int = 30, account_ids: List[str] = None) -> List[Dict]:
        """Get transactions for the last N days.

        Args:
            days: Number of days to look back
            account_ids: Optional list of account IDs to filter by

        Returns:
            List of transaction dictionaries
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        filtered = [
            t for t in self.transactions
            if t['date'] >= cutoff_date
        ]

        if account_ids:
            filtered = [t for t in filtered if t.get('account_id') in account_ids]

        return filtered

    def get_all_transactions(self) -> List[Dict]:
        """Get all transactions.

        Returns:
            List of all transaction dictionaries
        """
        return self.transactions

    def get_balance(self, account_id: str = None) -> float:
        """Get account balance(s).

        Args:
            account_id: Optional specific account ID

        Returns:
            Balance or total balance
        """
        if account_id:
            account = next((a for a in self.accounts if a['id'] == account_id), None)
            return account['balance'] if account else 0.0

        return sum(a['balance'] for a in self.accounts)

    def sync_transactions(self) -> Dict:
        """Simulate syncing transactions (no-op for mock).

        Returns:
            Status dictionary
        """
        return {
            'status': 'success',
            'new_transactions': 0,
            'last_sync': datetime.now()
        }

    def connect_account(self, institution: str) -> Dict:
        """Simulate connecting a new account.

        Args:
            institution: Institution name

        Returns:
            New account dictionary
        """
        new_account = {
            'id': f'mock_account_{len(self.accounts) + 1}',
            'institution': institution,
            'name': 'Checking',
            'mask': str(random.randint(1000, 9999)),
            'balance': random.uniform(500, 10000),
            'status': 'connected'
        }
        self.accounts.append(new_account)
        return new_account

    def disconnect_account(self, account_id: str) -> bool:
        """Simulate disconnecting an account.

        Args:
            account_id: Account ID to disconnect

        Returns:
            Success status
        """
        self.accounts = [a for a in self.accounts if a['id'] != account_id]
        return True
