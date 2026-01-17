"""Account-related MCP tools."""

from datetime import datetime, timezone
from decimal import Decimal

from mcp_frollo.models import Account, AccountType, Balance


def get_mock_accounts() -> list[Account]:
    """Return mock account data for testing."""
    now = datetime.now(timezone.utc)

    return [
        Account(
            id="acc-001",
            name="Everyday Account",
            account_number_masked="****1234",
            account_type=AccountType.TRANSACTION,
            institution_name="Mock Bank",
            balance=Balance(
                account_id="acc-001",
                current=Decimal("1250.50"),
                available=Decimal("1200.00"),
                currency="AUD",
                updated_at=now,
            ),
        ),
        Account(
            id="acc-002",
            name="Savings Account",
            account_number_masked="****5678",
            account_type=AccountType.SAVINGS,
            institution_name="Mock Bank",
            balance=Balance(
                account_id="acc-002",
                current=Decimal("15420.00"),
                available=Decimal("15420.00"),
                currency="AUD",
                updated_at=now,
            ),
        ),
        Account(
            id="acc-003",
            name="Credit Card",
            account_number_masked="****9012",
            account_type=AccountType.CREDIT_CARD,
            institution_name="Mock Credit Union",
            balance=Balance(
                account_id="acc-003",
                current=Decimal("-850.25"),
                available=Decimal("4149.75"),
                currency="AUD",
                updated_at=now,
            ),
        ),
    ]


async def get_accounts() -> list[dict]:
    """
    Get all linked bank accounts with current balances.

    Returns a list of accounts including:
    - Account name and number (masked)
    - Account type (transaction, savings, credit card, loan)
    - Current balance and available funds
    - Institution name
    """
    accounts = get_mock_accounts()
    return [account.model_dump(mode="json") for account in accounts]
