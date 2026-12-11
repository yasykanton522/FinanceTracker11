
from decimal import Decimal
import pytest

from app.transaction import validate_transaction
from app.budgets import validate_budget


def test_transaction_rejects_invalid_kind():
    with pytest.raises(ValueError):
        validate_transaction(
            user_id=1,
            account_id=1,
            category_id=1,
            amount=100,
            kind="wrong"
        )


@pytest.mark.parametrize("amount", [0, -100, "abc", None])
def test_transaction_rejects_invalid_amount(amount):
    with pytest.raises(ValueError):
        validate_transaction(
            user_id=1,
            account_id=1,
            category_id=1,
            amount=amount,
            kind="expense"
        )


@pytest.mark.parametrize("month", [0, 13, -1])
def test_budget_rejects_invalid_month(month):
    with pytest.raises(ValueError):
        validate_budget(
            user_id=1,
            category_id=1,
            amount=1000,
            month=month,
            year=2026
        )


@pytest.mark.parametrize("amount", [0, -100, "abc", None])
def test_budget_rejects_invalid_amount(amount):
    with pytest.raises(ValueError):
        validate_budget(
            user_id=1,
            category_id=1,
            amount=amount,
            month=12,
            year=2026
        )
