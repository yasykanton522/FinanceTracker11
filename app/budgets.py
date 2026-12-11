
from decimal import Decimal, InvalidOperation

from .extensions import db
from .finance_models import BudgetLimit, Transaction
from .models import Category


def validate_budget(user_id, category_id, amount, month, year):
    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Некорректная сумма лимита")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Лимит должен быть положительным")

    if not isinstance(month, int) or not 1 <= month <= 12:
        raise ValueError("Месяц должен быть от 1 до 12")

    if not isinstance(year, int) or not 2000 <= year <= 2100:
        raise ValueError("Некорректный год")

    category = Category.query.filter_by(
        id=category_id,
        user_id=user_id
    ).first()

    if category is None:
        raise ValueError("Категория не найдена")

    if category.kind != "expense":
        raise ValueError("Лимит можно установить только для расходов")

    return amount


def add_budget(user_id, category_id, amount, month, year):
    amount = validate_budget(
        user_id, category_id, amount, month, year
    )

    existing = BudgetLimit.query.filter_by(
        user_id=user_id,
        category_id=category_id,
        month=month,
        year=year
    ).first()

    if existing:
        raise ValueError("Лимит для этой категории уже существует")

    budget = BudgetLimit(
        user_id=user_id,
        category_id=category_id,
        amount=amount,
        month=month,
        year=year
    )

    db.session.add(budget)
    db.session.commit()

    return budget


def get_budgets(user_id, month=None, year=None):
    query = BudgetLimit.query.filter_by(user_id=user_id)

    if month is not None:
        query = query.filter_by(month=month)

    if year is not None:
        query = query.filter_by(year=year)

    return query.order_by(
        BudgetLimit.year.desc(),
        BudgetLimit.month.desc()
    ).all()


def update_budget(user_id, budget_id, **changes):
    budget = BudgetLimit.query.filter_by(
        id=budget_id,
        user_id=user_id
    ).first()

    if budget is None:
        raise ValueError("Лимит не найден")

    category_id = changes.get("category_id", budget.category_id)
    amount = changes.get("amount", budget.amount)
    month = changes.get("month", budget.month)
    year = changes.get("year", budget.year)

    amount = validate_budget(
        user_id, category_id, amount, month, year
    )

    duplicate = BudgetLimit.query.filter(
        BudgetLimit.user_id == user_id,
        BudgetLimit.category_id == category_id,
        BudgetLimit.month == month,
        BudgetLimit.year == year,
        BudgetLimit.id != budget_id
    ).first()

    if duplicate:
        raise ValueError("Такой лимит уже существует")

    budget.category_id = category_id
    budget.amount = amount
    budget.month = month
    budget.year = year

    db.session.commit()

    return budget


def delete_budget(user_id, budget_id):
    budget = BudgetLimit.query.filter_by(
        id=budget_id,
        user_id=user_id
    ).first()

    if budget is None:
        raise ValueError("Лимит не найден")

    db.session.delete(budget)
    db.session.commit()


def get_budget_status(user_id, budget_id):
    budget = BudgetLimit.query.filter_by(
        id=budget_id,
        user_id=user_id
    ).first()

    if budget is None:
        raise ValueError("Лимит не найден")

    spent = db.session.query(
        db.func.coalesce(db.func.sum(Transaction.amount), 0)
    ).filter(
        Transaction.user_id == user_id,
        Transaction.category_id == budget.category_id,
        Transaction.kind == "expense",
        db.extract("month", Transaction.date) == budget.month,
        db.extract("year", Transaction.date) == budget.year
    ).scalar()

    spent = Decimal(str(spent))
    remaining = budget.amount - spent
    percent = float(spent / budget.amount * 100)

    return {
        "budget": budget.amount,
        "spent": spent,
        "remaining": remaining,
        "percent": round(percent, 2),
        "exceeded": spent > budget.amount
    }
