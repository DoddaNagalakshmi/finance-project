from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import jwt_required
from openai import OpenAIError

from ai.chatbot import answer_intent, is_general_education_question
from ai.openai_assistant import answer_general_question
from models import Budget, SavingsGoal, Transaction
from routes.common import current_user
from utils.validation import required_text

bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")


@bp.post("")
@bp.post("/message")
@jwt_required()
def chat():
    data = request.get_json(silent=True) or {}
    try:
        message = required_text(data.get("message"), "message", 1000)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    user = current_user()
    transactions = Transaction.query.filter_by(user_id=user.id).all()
    budgets = Budget.query.filter_by(user_id=user.id).all()
    goals = SavingsGoal.query.filter_by(user_id=user.id).all()
    response = None if is_general_education_question(message) else answer_intent(
        message, transactions, budgets, goals
    )
    if response is not None:
        return jsonify(response=response, message=response, provider="local")

    api_key = current_app.config.get("OPENAI_API_KEY")
    if not api_key:
        response = (
            "I can answer questions about your recorded spending, income, budgets, "
            "savings goals, or recent transactions. General AI answers are unavailable "
            "until OPENAI_API_KEY is configured on the backend."
        )
        return jsonify(response=response, message=response, provider="local")
    try:
        response = answer_general_question(
            message, api_key, current_app.config["OPENAI_MODEL"]
        )
    except (OpenAIError, RuntimeError):
        current_app.logger.exception("OpenAI assistant request failed")
        return jsonify(error="The external AI assistant is temporarily unavailable."), 502
    return jsonify(response=response, message=response, provider="openai")
