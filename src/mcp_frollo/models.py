"""Pydantic models for Frollo data types."""

from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel


class AccountType(str, Enum):
    TRANSACTION = "transaction"
    SAVINGS = "savings"
    CREDIT_CARD = "credit_card"
    LOAN = "loan"
    MORTGAGE = "mortgage"
    INVESTMENT = "investment"


class Balance(BaseModel):
    """Account balance information."""

    account_id: str
    current: Decimal
    available: Decimal | None = None
    currency: str = "AUD"
    updated_at: datetime


class Account(BaseModel):
    """Bank account information."""

    id: str
    name: str
    account_number_masked: str
    account_type: AccountType
    institution_name: str
    balance: Balance
    status: str = "active"
