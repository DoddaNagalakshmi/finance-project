from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ai.analytics import detect_anomalies, transaction_insights
from ai.categorizer import categorize
from models import Transaction
from routes.common import current_user
from utils.validation import required_text
from ai.analytics import monthly_prediction
from routes.chatbot import chat as chatbot_chat
from utils.activity import log_activity
from database import db

bp = Blueprint("ai", __name__, url_prefix="/api/ai")


@bp.post("/categorize")
@jwt_required()
def categorize_description():
    data = request.get_json(silent=True) or {}
    try:
        description = required_text(data.get("description"), "description")
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    category, confidence = categorize(description)
    user = current_user()
    log_activity("ai_analysis_request", user.id, {"feature": "categorize"})
    db.session.commit()
    return jsonify(category=category, confidence=round(confidence, 3))


@bp.get("/insights")
@bp.get("/analysis")
@jwt_required()
def insights():
    user = current_user()
    items = Transaction.query.filter_by(user_id=user.id).all()
    log_activity("ai_analysis_request", user.id, {"feature": "insights"})
    db.session.commit()
    analysis = transaction_insights(items)
    anomalies = detect_anomalies(items)
    categories = analysis["category_spending"]
    monthly = analysis["monthly_spending"]
    result = {
        "highest_category": categories[0] if categories else None,
        "lowest_category": categories[-1] if categories else None,
        "average_monthly_spending": (sum(x["amount"] for x in monthly) / len(monthly)) if monthly else 0,
        "savings_percentage": analysis["savings_rate"],
        "unusual_expenses": anomalies,
        "insights": analysis["tips"] + [f"{len(categories)} spending categories recorded."],
        "suggestions": ["Review discretionary categories before the next month.",
                        "Set category budgets for your highest spending areas."]
    }
    return jsonify(result)


@bp.get("/anomalies")
@jwt_required()
def anomalies():
    items = Transaction.query.filter_by(user_id=current_user().id).all()
    return jsonify(anomalies=detect_anomalies(items))


@bp.get("/predictions")
@jwt_required()
def predictions():
    user = current_user()
    items = Transaction.query.filter_by(user_id=user.id).all()
    log_activity("ai_analysis_request", user.id, {"feature": "predictions"})
    db.session.commit()
    prediction = monthly_prediction(items)
    if prediction["insufficient_data"]:
        return jsonify(sufficient=False, message=prediction["message"],
                       months_available=prediction["months_available"])
    observed = prediction.get("based_on", [])
    trend = [{"month": month, "actual": 0, "predicted": prediction["prediction"]} for month in observed]
    income = sum(float(t.amount) for t in items if t.type == "income")
    expenses = sum(float(t.amount) for t in items if t.type == "expense")
    return jsonify(sufficient=True, predicted_next_month=prediction["prediction"],
                   estimated_savings=round(max(income - expenses, 0), 2),
                   confidence=prediction["confidence"], trend=trend)


@bp.post("/chat")
@jwt_required()
def ai_chat():
    user = current_user()
    log_activity("ai_analysis_request", user.id, {"feature": "chat"})
    db.session.commit()
    return chatbot_chat()
