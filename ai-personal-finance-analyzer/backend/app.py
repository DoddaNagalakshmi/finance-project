from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

load_dotenv()

from config import Config
from database import db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    db.init_app(app)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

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

    for blueprint in (auth_bp, transactions_bp, dashboard_bp, ai_bp, predictions_bp,
                      chatbot_bp, budgets_bp, savings_bp, reports_bp, notifications_bp,
                      profile_bp):
        app.register_blueprint(blueprint)

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    with app.app_context():
        db.create_all()
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
