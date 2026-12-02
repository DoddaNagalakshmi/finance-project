from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from database import db
from models import Notification
from routes.common import current_user

bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


@bp.get("")
@jwt_required()
def list_notifications():
    items = Notification.query.filter_by(user_id=current_user().id).order_by(Notification.created_at.desc()).all()
    return jsonify(notifications=[item.to_dict() for item in items],
                   unread_count=sum(not item.read for item in items))


@bp.patch("/<int:notification_id>/read")
@bp.put("/<int:notification_id>/read")
@jwt_required()
def mark_read(notification_id):
    item = Notification.query.filter_by(id=notification_id, user_id=current_user().id).first()
    if not item:
        return jsonify(error="notification not found"), 404
    item.read = True
    db.session.commit()
    return jsonify(notification=item.to_dict())


@bp.post("/read-all")
@jwt_required()
def mark_all_read():
    Notification.query.filter_by(user_id=current_user().id, read=False).update({"read": True})
    db.session.commit()
    return jsonify(message="notifications marked as read")
