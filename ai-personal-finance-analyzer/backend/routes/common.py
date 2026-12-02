from flask_jwt_extended import get_jwt_identity
from database import db

from models import User


def current_user():
    return db.session.get(User, int(get_jwt_identity()))
