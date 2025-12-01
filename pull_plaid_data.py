"""Script to pull dummy transaction data from Plaid Sandbox to see structure."""
import os
import json
from datetime import datetime, timedelta
from plaid.api import plaid_api
from plaid.model.transactions_get_request import TransactionsGetRequest
from plaid.model.transactions_get_request_options import TransactionsGetRequestOptions
import plaid
from plaid.api_client import ApiClient
from plaid.configuration import Configuration


def pull_sandbox_transactions():
    """Pull dummy transactions from Plaid Sandbox to see structure."""
    client_id = os.environ.get('PLAID_CLIENT_ID')
    secret = os.environ.get('PLAID_SECRET')

    if not client_id or not secret:
        print("Error: PLAID_CLIENT_ID and PLAID_SECRET environment variables must be set")
        return

    access_token = os.environ.get('PLAID_SANDBOX_ACCESS_TOKEN')

    if not access_token:
        print("Error: PLAID_SANDBOX_ACCESS_TOKEN not set")
        print("You need to create a sandbox item first")
        return

    configuration = Configuration(
        host=plaid.Environment.Sandbox,
        api_key={
            'clientId': client_id,
            'secret': secret,
        }
    )

    api_client = ApiClient(configuration)
    client = plaid_api.PlaidApi(api_client)

    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=90)

    request = TransactionsGetRequest(
        access_token=access_token,
        start_date=start_date,
        end_date=end_date,
        options=TransactionsGetRequestOptions(
            count=500,
            offset=0
        )
    )

    try:
        response = client.transactions_get(request)
        transactions = response['transactions']

        output_file = 'plaid_structure_sample.json'
        with open(output_file, 'w') as f:
            json.dump(transactions, f, indent=2, default=str)

        print(f"Successfully pulled {len(transactions)} sample transactions from Sandbox")
        print(f"Saved to {output_file}")

        if transactions:
            print("\nSample transaction structure:")
            print(json.dumps(transactions[0], indent=2, default=str))

        return transactions

    except plaid.ApiException as e:
        print(f"Plaid API error: {e}")
        return None


if __name__ == "__main__":
    pull_sandbox_transactions()
