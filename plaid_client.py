from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum
import json
import urllib.error
import urllib.request

try:
    import requests
except ImportError:
    requests = None


class PlaidEnvironment(Enum):
    """Plaid API environment options."""
    SANDBOX = "https://sandbox.plaid.com"
    DEVELOPMENT = "https://development.plaid.com"
    PRODUCTION = "https://production.plaid.com"


class PlaidProduct(Enum):
    """Plaid product types."""
    TRANSACTIONS = "transactions"
    AUTH = "auth"
    IDENTITY = "identity"
    ASSETS = "assets"
    INVESTMENTS = "investments"
    LIABILITIES = "liabilities"


class PlaidCountryCode(Enum):
    """Supported country codes."""
    US = "US"
    CA = "CA"
    GB = "GB"
    ES = "ES"
    FR = "FR"
    IE = "IE"
    NL = "NL"


class PlaidClient:
    """Client for interacting with Plaid API."""

    def __init__(
        self,
        client_id: str,
        secret: str,
        environment: PlaidEnvironment = PlaidEnvironment.SANDBOX
    ):
        """Initialize Plaid client.

        Args:
            client_id: Plaid client ID
            secret: Plaid secret key
            environment: Plaid environment to use
        """
        self.client_id = client_id
        self.secret = secret
        self.environment = environment.value
        self.base_headers = {
            'Content-Type': 'application/json'
        }

    def _make_request(self, endpoint: str, payload: Dict) -> Dict:
        """Make request to Plaid API.

        Args:
            endpoint: API endpoint path
            payload: Request payload

        Returns:
            Response data as dictionary

        Raises:
            Exception: If request fails
        """
        url = f"{self.environment}/{endpoint}"
        request_payload = dict(payload)
        request_payload['client_id'] = self.client_id
        request_payload['secret'] = self.secret

        if requests is not None:
            try:
                response = requests.post(url, json=request_payload, headers=self.base_headers)
                if response.status_code >= 400:
                    try:
                        err_body = response.json()
                        err_msg = err_body.get('error_message') or err_body.get('error_code') or response.text
                    except Exception:
                        err_msg = response.text
                    raise Exception(f"Plaid API HTTP {response.status_code}: {err_msg}")
                return response.json()
            except requests.exceptions.RequestException as e:
                raise Exception(f"Plaid API request failed: {e}") from e

        data = json.dumps(request_payload).encode('utf-8')
        req = urllib.request.Request(
            url,
            data=data,
            headers=self.base_headers,
            method='POST'
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            body_text = e.read().decode('utf-8', errors='replace')
            try:
                err_body = json.loads(body_text)
                err_msg = err_body.get('error_message') or err_body.get('error_code') or body_text
            except Exception:
                err_msg = body_text
            raise Exception(f"Plaid API HTTP {e.code}: {err_msg}") from e
        except urllib.error.URLError as e:
            raise Exception(f"Plaid API request failed: {e}") from e

    def create_link_token(
        self,
        user_id: str,
        products: List[PlaidProduct],
        country_codes: List[PlaidCountryCode],
        language: str = "en",
        redirect_uri: Optional[str] = None
    ) -> Dict:
        """Create a link token for Plaid Link.

        Args:
            user_id: Unique user identifier
            products: List of Plaid products to use
            country_codes: List of country codes
            language: Language code
            redirect_uri: OAuth redirect URI

        Returns:
            Link token response
        """
        payload = {
            'user': {'client_user_id': user_id},
            'client_name': 'Budget App',
            'products': [p.value for p in products],
            'country_codes': [c.value for c in country_codes],
            'language': language
        }

        if redirect_uri:
            payload['redirect_uri'] = redirect_uri

        return self._make_request('link/token/create', payload)

    def exchange_public_token(self, public_token: str) -> Dict:
        """Exchange public token for access token.

        Args:
            public_token: Public token from Plaid Link

        Returns:
            Access token response
        """
        payload = {'public_token': public_token}
        return self._make_request('item/public_token/exchange', payload)

    def get_accounts(self, access_token: str) -> Dict:
        """Get account information.

        Args:
            access_token: Plaid access token

        Returns:
            Accounts data
        """
        payload = {'access_token': access_token}
        return self._make_request('accounts/get', payload)

    def get_balance(self, access_token: str) -> Dict:
        """Get account balances.

        Args:
            access_token: Plaid access token

        Returns:
            Balance data
        """
        payload = {'access_token': access_token}
        return self._make_request('accounts/balance/get', payload)

    def get_transactions(
        self,
        access_token: str,
        start_date: datetime,
        end_date: datetime,
        account_ids: Optional[List[str]] = None
    ) -> Dict:
        """Get transactions for date range.

        Args:
            access_token: Plaid access token
            start_date: Start date for transactions
            end_date: End date for transactions
            account_ids: Optional list of specific account IDs

        Returns:
            Transactions data
        """
        payload = {
            'access_token': access_token,
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': end_date.strftime('%Y-%m-%d')
        }

        if account_ids:
            payload['account_ids'] = account_ids

        return self._make_request('transactions/get', payload)

    def get_recent_transactions(
        self,
        access_token: str,
        days: int = 30,
        account_ids: Optional[List[str]] = None
    ) -> Dict:
        """Get transactions for last N days.

        Args:
            access_token: Plaid access token
            days: Number of days to look back
            account_ids: Optional list of specific account IDs

        Returns:
            Transactions data
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        return self.get_transactions(access_token, start_date, end_date, account_ids)

    def get_item(self, access_token: str) -> Dict:
        """Get item information.

        Args:
            access_token: Plaid access token

        Returns:
            Item data
        """
        payload = {'access_token': access_token}
        return self._make_request('item/get', payload)

    def remove_item(self, access_token: str) -> Dict:
        """Remove an item.

        Args:
            access_token: Plaid access token

        Returns:
            Removal confirmation
        """
        payload = {'access_token': access_token}
        return self._make_request('item/remove', payload)

    def create_public_token(self, access_token: str) -> Dict:
        """Create a public token from access token.

        Args:
            access_token: Plaid access token

        Returns:
            Public token response
        """
        payload = {'access_token': access_token}
        return self._make_request('item/public_token/create', payload)

    def invalidate_access_token(self, access_token: str) -> Dict:
        """Invalidate and rotate access token.

        Args:
            access_token: Current access token

        Returns:
            New access token response
        """
        payload = {'access_token': access_token}
        return self._make_request('item/access_token/invalidate', payload)
