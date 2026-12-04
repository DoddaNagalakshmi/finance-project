from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from database import db


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user", server_default="user", index=True)
    account_status = db.Column(
        db.String(20), nullable=False, default="active", server_default="active", index=True
    )
    last_login_at = db.Column(db.DateTime, nullable=True, index=True)
    last_active_at = db.Column(db.DateTime, nullable=True, index=True)
    currency = db.Column(db.String(3), nullable=False, default="USD")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    transactions = db.relationship("Transaction", backref="user", lazy=True, cascade="all, delete-orphan")
    budgets = db.relationship("Budget", backref="user", lazy=True, cascade="all, delete-orphan")
    savings_goals = db.relationship("SavingsGoal", backref="user", lazy=True, cascade="all, delete-orphan")
    notifications = db.relationship("Notification", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email,
                "role": self.role, "account_status": self.account_status,
                "currency": self.currency, "created_at": self.created_at.isoformat(),
                "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
                "last_active_at": self.last_active_at.isoformat() if self.last_active_at else None}


class ActivityEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True, index=True)
    event_type = db.Column(db.String(50), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)
    session_id = db.Column(db.String(100), nullable=True, index=True)
    metadata_json = db.Column(db.Text, nullable=True)


class AdminAuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    action = db.Column(db.String(100), nullable=False, index=True)
    target_type = db.Column(db.String(50), nullable=True)
    target_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)


class SystemSetting(db.Model):
    key = db.Column(db.String(100), primary_key=True)
    value = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow)


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    type = db.Column(db.String(10), nullable=False)
    title = db.Column(db.String(100), nullable=True)
    transaction_type = db.Column(db.String(10), nullable=True)
    payment_method = db.Column(db.String(50), nullable=False, default="UPI")
    category = db.Column(db.String(60), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    date = db.Column(db.Date, nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def to_dict(self):
        kind = self.transaction_type or self.type
        return {"id": self.id, "title": self.title or self.description or self.category,
                "amount": float(self.amount), "transaction_type": kind, "type": kind,
                "transaction_date": self.date.isoformat(), "date": self.date.isoformat(),
                "payment_method": self.payment_method or "UPI",
                "category": self.category, "description": self.description or "",
                "created_at": self.created_at.isoformat()}


class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    category = db.Column(db.String(60), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    month = db.Column(db.String(7), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    __table_args__ = (db.UniqueConstraint("user_id", "category", "month", name="uq_budget_user_category_month"),)

    def to_dict(self, spent=0):
        amount = float(self.amount)
        return {"id": self.id, "category": self.category, "amount": amount,
                "month": self.month, "spent": round(float(spent), 2),
                "remaining": round(amount - float(spent), 2),
                "progress": round(min(float(spent) / amount * 100, 100), 1) if amount else 0}


class SavingsGoal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    target_amount = db.Column(db.Numeric(12, 2), nullable=False)
    current_amount = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    target_date = db.Column(db.Date, nullable=True)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def to_dict(self):
        target = float(self.target_amount)
        current = float(self.current_amount)
        return {"id": self.id, "goal_name": self.name, "name": self.name,
                "target_amount": target, "current_amount": current,
                "target_date": self.target_date.isoformat() if self.target_date else None,
                "description": self.description or "",
                "progress": round(min(current / target * 100, 100), 1) if target else 0}


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    title = db.Column(db.String(120), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    read = db.Column(db.Boolean, nullable=False, default=False)
    notification_type = db.Column(db.String(50), nullable=False, default="general")
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "message": self.message,
                "is_read": self.read, "read": self.read,
                "notification_type": self.notification_type,
                "created_at": self.created_at.isoformat()}
