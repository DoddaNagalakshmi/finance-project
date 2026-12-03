from datetime import date
from decimal import Decimal

from app import create_app
from database import db
from models import Budget, Notification, SavingsGoal, Transaction, User


DEMO_EMAIL = "demo@finova.local"
DEMO_PASSWORD = "Finance123!"


def previous_month(year, month, offset):
    index = year * 12 + month - 1 - offset
    return index // 12, index % 12 + 1


def seed():
    app = create_app()
    with app.app_context():
        user = User.query.filter_by(email=DEMO_EMAIL).first()
        if not user:
            user = User(name="Demo User", email=DEMO_EMAIL, currency="INR",
                        role="user", account_status="active")
            user.set_password(DEMO_PASSWORD)
            db.session.add(user)
            db.session.flush()
        else:
            user.set_password(DEMO_PASSWORD)
        if Transaction.query.filter_by(user_id=user.id).count() == 0:
            today = date.today()
            templates = [
                ("income", "Income", "Monthly salary", 4200),
                ("expense", "Housing", "Apartment rent", 1450),
                ("expense", "Groceries", "Weekly groceries", 115),
                ("expense", "Groceries", "Supermarket", 82),
                ("expense", "Utilities", "Electric and internet", 165),
                ("expense", "Transport", "Fuel and transit", 120),
                ("expense", "Dining", "Restaurant dinner", 68),
                ("expense", "Health", "Pharmacy", 34),
                ("expense", "Entertainment", "Streaming subscriptions", 28),
                ("expense", "Shopping", "Household purchase", 95),
            ]
            for offset in range(3, -1, -1):
                year, month = previous_month(today.year, today.month, offset)
                for index, (kind, category, description, amount) in enumerate(templates):
                    day = min(3 + index * 2, 27)
                    db.session.add(Transaction(
                        user_id=user.id, type=kind, category=category, description=description,
                        title=description, transaction_type=kind, payment_method="UPI",
                        amount=Decimal(str(amount + (offset * 3 if kind == "expense" else 0))),
                        date=date(year, month, min(day, __import__("calendar").monthrange(year, month)[1])),
                    ))
            db.session.flush()
        month = date.today().strftime("%Y-%m")
        for category, amount in (("Groceries", 500), ("Dining", 250), ("Transport", 300), ("Shopping", 250)):
            if not Budget.query.filter_by(user_id=user.id, category=category, month=month).first():
                db.session.add(Budget(user_id=user.id, category=category, amount=Decimal(str(amount)), month=month))
        if not SavingsGoal.query.filter_by(user_id=user.id).first():
            db.session.add(SavingsGoal(user_id=user.id, name="Emergency fund",
                target_amount=Decimal("10000"), current_amount=Decimal("2750"),
                target_date=date(today.year + 1, today.month, min(today.day, 28))))
        if not Notification.query.filter_by(user_id=user.id).first():
            db.session.add(Notification(user_id=user.id, title="Welcome to Finova AI",
                message="Your demo account is ready. Explore your spending and budget insights."))
        db.session.commit()
        print(f"Seeded demo account: {DEMO_EMAIL} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed()
