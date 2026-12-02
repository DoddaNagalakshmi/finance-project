from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ai.analytics import monthly_prediction
from models import Transaction
from routes.common import current_user

bp = Blueprint("predictions", __name__, url_prefix="/api/predictions")


@bp.get("")
@bp.get("/monthly")
@jwt_required()
def predict():
    month = request.args.get("month")
    if month:
        import re
        if not re.fullmatch(r"\d{4}-\d{2}", month) or not 1 <= int(month[-2:]) <= 12:
            return jsonify(error="month must use YYYY-MM format"), 400
    items = Transaction.query.filter_by(user_id=current_user().id).all()
    return jsonify(monthly_prediction(items, month))
