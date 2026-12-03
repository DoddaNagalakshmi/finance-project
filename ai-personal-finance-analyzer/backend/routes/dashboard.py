from datetime import date, datetime, timezone

from collections import defaultdict
from datetime import timedelta
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ai.analytics import transaction_insights
from models import Budget, Transaction
from routes.common import current_user
from utils.activity import log_activity
from database import db

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@bp.get("")
@bp.get("/summary")
@jwt_required()
def summary():
    user = current_user()
    user.last_active_at = datetime.now(timezone.utc).replace(tzinfo=None)
    log_activity("dashboard_visit", user.id)
    db.session.commit()
    transactions = Transaction.query.filter_by(user_id=user.id).all()
    result = transaction_insights(transactions)
    result["total_income"] = result["income"]
    result["total_expenses"] = result["expenses"]
    result["balance"] = result["net_savings"]
    result["savings"] = result["net_savings"]
    result["ai_summary"] = "; ".join(result.get("tips", [])) or "Add transactions to generate insights."
    month = date.today().strftime("%Y-%m")
    result["recent_transactions"] = [t.to_dict() for t in
        sorted(transactions, key=lambda t: (t.date, t.id), reverse=True)[:5]]
    budgets = Budget.query.filter_by(user_id=user.id, month=month).all()
    current_expenses = [t for t in transactions if t.type == "expense" and t.date.strftime("%Y-%m") == month]
    monthly_budget = sum(float(b.amount) for b in budgets)
    monthly_spent = sum(float(t.amount) for t in current_expenses)
    result["monthly_budget"] = round(monthly_budget, 2)
    result["remaining_budget"] = round(monthly_budget - monthly_spent, 2)
    result["budgets"] = [b.to_dict(sum(float(t.amount) for t in current_expenses if t.category == b.category))
                         for b in budgets]
    result["currency"] = user.currency
    return jsonify(result)


@bp.get("/charts")
@jwt_required()
def charts():
    user = current_user()
    items = Transaction.query.filter_by(user_id=user.id).all()
    categories = defaultdict(float)
    monthly_income = defaultdict(float)
    monthly_expenses = defaultdict(float)
    for item in items:
        month = item.date.strftime("%Y-%m")
        if item.type == "income":
            monthly_income[month] += float(item.amount)
        else:
            monthly_expenses[month] += float(item.amount)
            categories[item.category] += float(item.amount)
    months = sorted(set(monthly_income) | set(monthly_expenses))
    weekly = defaultdict(float)
    today = date.today()
    for item in items:
        if item.type == "expense" and item.date >= today - timedelta(days=6):
            weekly[item.date.strftime("%a")] += float(item.amount)
    day_order = [(today - timedelta(days=i)).strftime("%a") for i in range(6, -1, -1)]
    return jsonify(
        monthly=[{"month": month, "income": round(monthly_income[month], 2),
                  "expenses": round(monthly_expenses[month], 2)} for month in months],
        categories=[{"category": category, "amount": round(amount, 2)}
                    for category, amount in sorted(categories.items(), key=lambda pair: pair[1], reverse=True)],
        weekly=[{"day": day, "amount": round(weekly[day], 2)} for day in day_order]
    )
