
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

from .extensions import db
from .finance_models import Transaction
from .models import Account, Category


def validate_transaction(user_id, account_id, category_id, amount, kind):
    if kind not in ("income", "expense"):
        raise ValueError("Неверный тип операции")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Некорректная сумма")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Сумма должна быть положительной")

    account = Account.query.filter_by(
        id=account_id,
        user_id=user_id
    ).first()

    if account is None:
        raise ValueError("Счёт не найден")

    category = Category.query.filter_by(
        id=category_id,
        user_id=user_id
    ).first()

    if category is None:
        raise ValueError("Категория не найдена")

    if category.kind != kind:
        raise ValueError("Тип категории не соответствует операции")

    return amount


def add_transaction(user_id, account_id, category_id,
                    amount, kind, date=None, comment=None):

    amount = validate_transaction(
        user_id, account_id, category_id, amount, kind
    )

    transaction = Transaction(
        user_id=user_id,
        account_id=account_id,
        category_id=category_id,
        amount=amount,
        kind=kind,
        date=date or datetime.now(timezone.utc),
        comment=comment
    )

    db.session.add(transaction)
    db.session.commit()

    return transaction


def get_transactions(user_id, page=1, per_page=10,
                     search=None, category_id=None,
                     account_id=None, date_from=None,
                     date_to=None):

    query = Transaction.query.filter_by(user_id=user_id)

    if search:
        query = query.filter(Transaction.comment.ilike(f"%{search}%"))

    if category_id is not None:
        query = query.filter_by(category_id=category_id)

    if account_id is not None:
        query = query.filter_by(account_id=account_id)

    if date_from:
        query = query.filter(Transaction.date >= date_from)

    if date_to:
        query = query.filter(Transaction.date <= date_to)

    return query.order_by(
        Transaction.date.desc()
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )


def update_transaction(user_id, transaction_id, **changes):

    transaction = Transaction.query.filter_by(
        id=transaction_id,
        user_id=user_id
    ).first()

    if transaction is None:
        raise ValueError("Транзакция не найдена")

    account_id = changes.get("account_id", transaction.account_id)
    category_id = changes.get("category_id", transaction.category_id)
    amount = changes.get("amount", transaction.amount)
    kind = changes.get("kind", transaction.kind)

    amount = validate_transaction(
        user_id, account_id, category_id, amount, kind
    )

    transaction.account_id = account_id
    transaction.category_id = category_id
    transaction.amount = amount
    transaction.kind = kind

    if "date" in changes:
        transaction.date = changes["date"]

    if "comment" in changes:
        transaction.comment = changes["comment"]

    db.session.commit()

    return transaction


def delete_transaction(user_id, transaction_id):

    transaction = Transaction.query.filter_by(
        id=transaction_id,
        user_id=user_id
    ).first()

    if transaction is None:
        raise ValueError("Транзакция не найдена")

    db.session.delete(transaction)
    db.session.commit()


def calculate_account_balance(user_id, account_id):

    account = Account.query.filter_by(
        id=account_id,
        user_id=user_id
    ).first()

    if account is None:
        raise ValueError("Счёт не найден")

    income = db.session.query(
        db.func.coalesce(db.func.sum(Transaction.amount), 0)
    ).filter_by(
        user_id=user_id,
        account_id=account_id,
        kind="income"
    ).scalar()

    expense = db.session.query(
        db.func.coalesce(db.func.sum(Transaction.amount), 0)
    ).filter_by(
        user_id=user_id,
        account_id=account_id,
        kind="expense"
    ).scalar()

    return account.initial_balance + income - expense
