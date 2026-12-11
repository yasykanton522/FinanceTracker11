from datetime import datetime, timezone

from .extensions import db


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    account_id = db.Column(
        db.Integer,
        db.ForeignKey("accounts.id"),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False
    )

    amount = db.Column(db.Numeric(12, 2), nullable=False)

    kind = db.Column(db.String(10), nullable=False)

    date = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    comment = db.Column(db.String(255))

    account = db.relationship("Account")
    category = db.relationship("Category")