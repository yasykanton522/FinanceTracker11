
from decimal import Decimal

from .extensions import db
from .finance_models import Transaction
from .models import Category


def get_monthly_summary(user_id, year):
    income_data = [Decimal("0") for _ in range(12)]
    expense_data = [Decimal("0") for _ in range(12)]

    transactions = Transaction.query.filter(
        Transaction.user_id == user_id,
        db.extract("year", Transaction.date) == year
    ).all()

    for transaction in transactions:
        month_index = transaction.date.month - 1

        if transaction.kind == "income":
            income_data[month_index] += transaction.amount
        elif transaction.kind == "expense":
            expense_data[month_index] += transaction.amount

    return {
        "labels": [
            "Январь", "Февраль", "Март", "Апрель",
            "Май", "Июнь", "Июль", "Август",
            "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
        ],
        "income": [float(value) for value in income_data],
        "expenses": [float(value) for value in expense_data]
    }


def get_category_expenses(user_id, year, month):
    results = db.session.query(
        Category.name,
        db.func.sum(Transaction.amount)
    ).join(
        Transaction,
        Transaction.category_id == Category.id
    ).filter(
        Transaction.user_id == user_id,
        Transaction.kind == "expense",
        Category.user_id == user_id,
        db.extract("year", Transaction.date) == year,
        db.extract("month", Transaction.date) == month
    ).group_by(
        Category.id,
        Category.name
    ).all()

    return {
        "labels": [result[0] for result in results],
        "values": [float(result[1]) for result in results]
    }


def get_dashboard_summary(user_id, year, month):
    transactions = Transaction.query.filter(
        Transaction.user_id == user_id,
        db.extract("year", Transaction.date) == year,
        db.extract("month", Transaction.date) == month
    ).all()

    income = sum(
        (t.amount for t in transactions if t.kind == "income"),
        Decimal("0")
    )

    expenses = sum(
        (t.amount for t in transactions if t.kind == "expense"),
        Decimal("0")
    )

    return {
        "income": float(income),
        "expenses": float(expenses),
        "balance": float(income - expenses),
        "transactions_count": len(transactions)
    }
