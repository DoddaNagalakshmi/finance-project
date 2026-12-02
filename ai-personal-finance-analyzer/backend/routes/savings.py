from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from database import db
from models import SavingsGoal
from routes.common import current_user
from utils.validation import parse_date, positive_amount, required_text

bp = Blueprint("savings", __name__, url_prefix="/api/savings")


@bp.get("")
@bp.get("/goals")
@jwt_required()
def list_goals():
    goals = SavingsGoal.query.filter_by(user_id=current_user().id).order_by(SavingsGoal.created_at.desc()).all()
    return jsonify(goals=[goal.to_dict() for goal in goals])


@bp.post("")
@bp.post("/goals")
@jwt_required()
def create_goal():
    data = request.get_json(silent=True) or {}
    try:
        name = required_text(data.get("goal_name", data.get("name")), "goal_name", 100)
        target = positive_amount(data.get("target_amount"))
        current = positive_amount(data.get("current_amount", 0.01)) if data.get("current_amount") else 0
        target_date = parse_date(data.get("target_date"), "target_date", required=False)
        goal = SavingsGoal(user_id=current_user().id, name=name, target_amount=target,
                           current_amount=current, target_date=target_date,
                           description=str(data.get("description") or "")[:255])
        db.session.add(goal)
        db.session.commit()
        return jsonify(goal=goal.to_dict()), 201
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400


@bp.patch("/<int:goal_id>")
@bp.put("/<int:goal_id>")
@bp.patch("/goals/<int:goal_id>")
@bp.put("/goals/<int:goal_id>")
@jwt_required()
def update_goal(goal_id):
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user().id).first()
    if not goal:
        return jsonify(error="savings goal not found"), 404
    data = request.get_json(silent=True) or {}
    try:
        if "goal_name" in data or "name" in data:
            goal.name = required_text(data.get("goal_name", data.get("name")), "goal_name", 100)
        if "target_amount" in data:
            goal.target_amount = positive_amount(data["target_amount"], "target_amount")
        if "current_amount" in data:
            value = positive_amount(data["current_amount"], "current_amount") if float(data["current_amount"]) > 0 else 0
            goal.current_amount = value
        if "target_date" in data:
            goal.target_date = parse_date(data["target_date"], "target_date", required=False)
        db.session.commit()
        return jsonify(goal=goal.to_dict())
    except (ValueError, TypeError) as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400


@bp.post("/<int:goal_id>/contributions")
@bp.post("/goals/<int:goal_id>/contributions")
@jwt_required()
def contribute(goal_id):
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user().id).first()
    if not goal:
        return jsonify(error="savings goal not found"), 404
    try:
        goal.current_amount = float(goal.current_amount) + float(positive_amount((request.get_json(silent=True) or {}).get("amount")))
        db.session.commit()
        return jsonify(goal=goal.to_dict())
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400


@bp.delete("/<int:goal_id>")
@bp.delete("/goals/<int:goal_id>")
@jwt_required()
def delete_goal(goal_id):
    goal = SavingsGoal.query.filter_by(id=goal_id, user_id=current_user().id).first()
    if not goal:
        return jsonify(error="savings goal not found"), 404
    db.session.delete(goal)
    db.session.commit()
    return jsonify(message="savings goal deleted")
