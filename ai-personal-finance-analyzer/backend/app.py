import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

from config import Config
from database import db


def create_app(test_config=None):
    app = Flask(__name__)

    @app.get("/")
    def home():
        return jsonify(
            message="AI Personal Finance Analyzer Backend is Running!",
            status="success",
        )

    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    if app.config["IS_PRODUCTION"] and not app.testing:
        required = ("SECRET_KEY", "JWT_SECRET_KEY", "CORS_ORIGINS")
        missing = [key for key in required if not os.getenv(key)]
        if missing:
            raise RuntimeError(
                "Production environment variables must be configured: "
                + ", ".join(missing)
            )
        cors_origins = app.config["CORS_ORIGINS"]
        origin_list = (
            cors_origins if isinstance(cors_origins, (list, tuple))
            else cors_origins.split(",")
        )
        if "*" in origin_list:
            raise RuntimeError("CORS_ORIGINS must list the deployed frontend origin in production.")
        if len(app.config["SECRET_KEY"]) < 32 or len(app.config["JWT_SECRET_KEY"]) < 32:
            raise RuntimeError("Production SECRET_KEY and JWT_SECRET_KEY must each be at least 32 characters.")
    db.init_app(app)
    JWTManager(app)
    origins = app.config["CORS_ORIGINS"]
    origin_list = [item.strip() for item in origins.split(",")] if isinstance(origins, str) else origins
    CORS(app, resources={r"/api/*": {"origins": origin_list}})
    Limiter(app=app, key_func=get_remote_address, default_limits=["240 per minute"])

    from routes.auth import bp as auth_bp
    from routes.transactions import bp as transactions_bp
    from routes.dashboard import bp as dashboard_bp
    from routes.ai_routes import bp as ai_bp
    from routes.predictions import bp as predictions_bp
    from routes.chatbot import bp as chatbot_bp
    from routes.budgets import bp as budgets_bp
    from routes.savings import bp as savings_bp
    from routes.reports import bp as reports_bp
    from routes.notifications import bp as notifications_bp
    from routes.profile import bp as profile_bp
    from routes.admin import bp as admin_bp

    for blueprint in (auth_bp, transactions_bp, dashboard_bp, ai_bp, predictions_bp,
                      chatbot_bp, budgets_bp, savings_bp, reports_bp, notifications_bp,
                      profile_bp, admin_bp):
        app.register_blueprint(blueprint)

    @app.post("/api/analytics/visit")
    def track_visit():
        from flask import request
        from database import db
        from utils.activity import log_activity
        from routes.common import current_user
        session_id = request.headers.get("X-Session-ID")
        user = None
        authorization = request.headers.get("Authorization", "")
        if authorization:
            try:
                from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
                verify_jwt_in_request(optional=True)
                identity = get_jwt_identity()
                if identity:
                    user = db.session.get(__import__("models").User, int(identity))
            except Exception:
                user = None
        log_activity("website_visit", user.id if user else None,
                     {"anonymous": user is None}, session_id=session_id)
        db.session.commit()
        return jsonify(status="tracked")

    @app.get("/api/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
        except SQLAlchemyError:
            app.logger.exception("Database health check failed")
            return jsonify(status="unhealthy", database="unavailable"), 503
        return jsonify(status="ok", database="connected")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
