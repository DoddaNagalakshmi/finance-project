from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from database import db
from routes.common import current_user
from utils.validation import required_text, validate_email

bp = Blueprint("profile", __name__, url_prefix="/api")


@bp.get("/profile")
@jwt_required()
def get_profile():
    return jsonify(user=current_user().to_dict())


@bp.put("/profile")
@bp.patch("/profile")
@jwt_required()
def update_profile():
    user = current_user()
    data = request.get_json(silent=True) or {}
    try:
        if "name" in data:
            user.name = required_text(data["name"], "name", 100)
        if "email" in data:
            email = required_text(data["email"], "email", 255).lower()
            if not validate_email(email):
                raise ValueError("email must be valid")
            user.email = email
        if "currency" in data:
            currency = required_text(data["currency"], "currency", 3).upper()
            if len(currency) != 3 or not currency.isalpha():
                raise ValueError("currency must be a three-letter code")
            user.currency = currency
        db.session.commit()
        return jsonify(user=user.to_dict())
    except ValueError as exc:
        db.session.rollback()
        return jsonify(error=str(exc)), 400


@bp.post("/auth/change-password")
@jwt_required()
def change_password():
    user = current_user()
    data = request.get_json(silent=True) or {}
    if not user.check_password(str(data.get("current_password", ""))):
        return jsonify(error="current password is incorrect"), 400
    password = data.get("new_password")
    if not isinstance(password, str) or len(password) < 8:
        return jsonify(error="new_password must be at least 8 characters"), 400
    user.set_password(password)
    db.session.commit()
    return jsonify(message="password updated")
