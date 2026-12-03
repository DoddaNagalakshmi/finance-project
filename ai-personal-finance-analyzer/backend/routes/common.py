from flask_jwt_extended import get_jwt_identity
from database import db

from models import User


def current_user():
    user = db.session.get(User, int(get_jwt_identity()))
    if user and user.account_status != "active":
        return None
    return user
