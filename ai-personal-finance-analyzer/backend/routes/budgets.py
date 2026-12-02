from datetime import date

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from sqlalchemy.exc import IntegrityError

from database import db
from models import Budget, Transaction
from routes.common import current_user
from utils.validation import positive_amount, required_text

bp = Blueprint("budgets", __name__, url_prefix="/api/budgets")


def budget_dict(budget):
    month = budget.month
    spent = sum(float(t.amount) for t in Transaction.query.filter_by(
        user_id=budget.user_id, category=budget.category, type="expense").all()
        if t.date.strftime("%Y-%m") == month)
    return budget.to_dict(spent)


@bp.get("")
@jwt_required()
def list_budgets():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    if len(month) != 7 or month[4:5] != "-" or not month[:4].isdigit() or not month[5:].isdigit() or not 1 <= int(month[5:]) <= 12:
        return jsonify(error="month must use YYYY-MM format"), 400
    budgets = Budget.query.filter_by(user_id=current_user().id, month=month).order_by(Budget.category).all()
    return jsonify(budgets=[budget_dict(b) for b in budgets], month=month)


@bp.post("")
@jwt_required()
def create_budget():
    data = request.get_json(silent=True) or {}
    try:
        category = required_text(data.get("category"), "category", 60)
        amount = positive_amount(data.get("amount"))
        month = data.get("month", date.today().strftime("%Y-%m"))
        if len(month) != 7 or month[4:5] != "-" or not month[:4].isdigit() or not month[5:].isdigit() or not 1 <= int(month[5:]) <= 12:
            raise ValueError("month must use YYYY-MM format")
        budget = Budget(user_id=current_user().id, category=category, amount=amount, month=month)
        db.session.add(budget)
        db.session.commit()
        return jsonify(budget=budget_dict(budget)), 201
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="a budget already exists for this category and month"), 409


@bp.put("/<int:budget_id>")
@bp.patch("/<int:budget_id>")
@jwt_required()
def update_budget(budget_id):
    budget = Budget.query.filter_by(id=budget_id, user_id=current_user().id).first()
    if not budget:
        return jsonify(error="budget not found"), 404
    data = request.get_json(silent=True) or {}
    try:
        if "category" in data:
            budget.category = required_text(data["category"], "category", 60)
        if "amount" in data:
            budget.amount = positive_amount(data["amount"])
        if "month" in data:
            month = data["month"]
            if len(month) != 7 or month[4:5] != "-" or not month[:4].isdigit() or not month[5:].isdigit() or not 1 <= int(month[5:]) <= 12:
                raise ValueError("month must use YYYY-MM format")
            budget.month = month
        db.session.commit()
        return jsonify(budget=budget_dict(budget))
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify(error="a budget already exists for this category and month"), 409


@bp.delete("/<int:budget_id>")
@jwt_required()
def delete_budget(budget_id):
    budget = Budget.query.filter_by(id=budget_id, user_id=current_user().id).first()
    if not budget:
        return jsonify(error="budget not found"), 404
    db.session.delete(budget)
    db.session.commit()
    return jsonify(message="budget deleted")
