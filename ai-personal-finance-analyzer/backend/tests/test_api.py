import pytest


def test_home_and_analytics_visit_routes(client, auth_headers):
    home = client.get("/")
    assert home.status_code == 200
    assert home.get_json() == {
        "message": "AI Personal Finance Analyzer Backend is Running!",
        "status": "success",
    }

    anonymous_visit = client.post("/api/analytics/visit")
    assert anonymous_visit.status_code == 200
    assert anonymous_visit.get_json() == {"status": "tracked"}

    authenticated_visit = client.post(
        "/api/analytics/visit",
        headers=auth_headers,
    )
    assert authenticated_visit.status_code == 200
    assert authenticated_visit.get_json() == {"status": "tracked"}


def test_auth_and_transaction_ownership(client, auth_headers):
    created = client.post("/api/transactions", headers=auth_headers, json={
        "title": "Coffee",
        "amount": 12.5,
        "transaction_type": "expense",
        "description": "coffee shop",
        "category": "Food",
        "transaction_date": "2026-01-02",
        "payment_method": "UPI"
    })
    assert created.status_code == 201
    assert created.get_json()["transaction"]["transaction_type"] == "expense"
    assert client.get("/api/transactions", headers=auth_headers).get_json()["total"] == 1

    other = client.post("/api/auth/register", json={
        "name": "Other",
        "email": "other@example.com",
        "password": "securepass2"
    })
    other_token = other.get_json()["access_token"]
    denied = client.get("/api/transactions/1",
                        headers={"Authorization": "Bearer " + other_token})
    assert denied.status_code == 404


def test_transaction_decimal_amount_validation(client, auth_headers):
    created = client.post("/api/transactions", headers=auth_headers, json={
        "title": "Decimal amount",
        "amount": 125.50,
        "transaction_type": "expense",
        "description": "test decimal",
        "category": "Food",
        "transaction_date": "2026-12-02",
        "payment_method": "UPI"
    })
    assert created.status_code == 201
    assert created.get_json()["transaction"]["amount"] == 125.5

    invalid = client.post("/api/transactions", headers=auth_headers, json={
        "title": "Invalid amount",
        "amount": 0,
        "transaction_type": "expense",
        "description": "invalid",
        "category": "Food",
        "transaction_date": "2026-12-02"
    })
    assert invalid.status_code == 400
    assert "amount" in invalid.get_json()["error"]


def test_validation_and_unauthorized(client, auth_headers):
    assert client.get("/api/dashboard").status_code == 401
    invalid = client.post("/api/transactions", headers=auth_headers, json={
        "amount": -2,
        "description": "Nope"
    })
    assert invalid.status_code == 400
    assert client.post("/api/auth/register", json={
        "name": "Bad",
        "email": "bad",
        "password": "12345678"
    }).status_code == 400


def test_budget_savings_reports_and_dashboard(client, auth_headers):
    client.post("/api/transactions", headers=auth_headers, json={
        "title": "Groceries",
        "amount": 60,
        "transaction_type": "expense",
        "description": "groceries",
        "category": "Groceries",
        "transaction_date": "2026-11-02"
    })
    budget = client.post("/api/budgets", headers=auth_headers, json={
        "category": "Groceries",
        "amount": 300,
        "month": "2026-11"
    })
    assert budget.status_code == 201
    assert budget.get_json()["budget"]["spent"] == 60

    goal = client.post("/api/savings", headers=auth_headers, json={
        "goal_name": "Trip",
        "target_amount": 1000
    })
    assert goal.status_code == 201
    assert client.post(
        "/api/savings/{}/contributions".format(goal.get_json()["goal"]["id"]),
        headers=auth_headers,
        json={"amount": 100}
    ).status_code == 200
    assert client.get("/api/dashboard", headers=auth_headers).status_code == 200
    report = client.get("/api/reports/csv", headers=auth_headers)
    assert report.status_code == 200
    assert "Groceries" in report.get_data(as_text=True)


def test_ai_prediction_and_chatbot(client, auth_headers):
    response = client.get("/api/ai/predictions", headers=auth_headers)
    assert response.status_code == 200
    assert response.get_json()["sufficient"] is False
    categorized = client.post("/api/ai/categorize", headers=auth_headers,
                              json={"description": "monthly coffee"})
    assert categorized.status_code == 200
    chat = client.post("/api/ai/chat", headers=auth_headers,
                       json={"message": "how much have I spent"})
    assert chat.status_code == 200
    assert "spent" in chat.get_json()["response"]


def test_personal_finance_chat_stays_local(client, auth_headers, app, monkeypatch):
    app.config["OPENAI_API_KEY"] = "test-key-not-used"

    def external_call(*_args):
        raise AssertionError("Personal transaction questions must not be sent externally")

    monkeypatch.setattr("routes.chatbot.answer_general_question", external_call)
    response = client.post("/api/ai/chat", headers=auth_headers,
                           json={"message": "how much have I spent"})
    assert response.status_code == 200
    assert response.get_json()["provider"] == "local"


def test_general_chat_uses_openai_without_transaction_data(
        client, auth_headers, app, monkeypatch):
    app.config["OPENAI_API_KEY"] = "test-key"
    captured = {}

    def external_call(message, api_key, model):
        captured.update(message=message, api_key=api_key, model=model)
        return "A budget can help organize monthly expenses."

    monkeypatch.setattr("routes.chatbot.answer_general_question", external_call)
    response = client.post("/api/ai/chat", headers=auth_headers,
                           json={"message": "Explain compound interest in general terms"})
    assert response.status_code == 200
    assert response.get_json()["provider"] == "openai"
    assert captured == {
        "message": "Explain compound interest in general terms",
        "api_key": "test-key",
        "model": app.config["OPENAI_MODEL"],
    }


def test_general_finance_concept_bypasses_personal_intents(client, auth_headers):
    response = client.post("/api/ai/chat", headers=auth_headers,
                           json={"message": "Explain what a monthly budget is"})
    assert response.status_code == 200
    assert response.get_json()["provider"] == "local"
    assert "OPENAI_API_KEY" in response.get_json()["response"]


def test_admin_permissions_and_user_status(client, app):
    from models import User
    with app.app_context():
        admin = User(name="Admin", email="admin@example.com",
                     role="admin", account_status="active")
        admin.set_password("long-admin-password")
        ordinary = User(name="Ordinary", email="ordinary@example.com",
                        role="user", account_status="active")
        ordinary.set_password("ordinary-password")
        from database import db
        db.session.add_all([admin, ordinary])
        db.session.commit()
        admin_id = admin.id
        ordinary_id = ordinary.id

    ordinary_login = client.post("/api/auth/login", json={
        "email": "ordinary@example.com",
        "password": "ordinary-password",
    })
    ordinary_token = ordinary_login.get_json()["access_token"]

    denied = client.get("/api/admin/dashboard", headers={
        "Authorization": "Bearer " + ordinary_token
    })
    assert denied.status_code == 403

    admin_login = client.post("/api/admin/auth/login", json={
        "email": "admin@example.com",
        "password": "long-admin-password",
    })
    assert admin_login.status_code == 200
    admin_token = admin_login.get_json()["access_token"]

    dashboard = client.get("/api/admin/dashboard", headers={
        "Authorization": "Bearer " + admin_token
    })
    assert dashboard.status_code == 200
    assert "total_registered_users" in dashboard.get_json()["cards"]

    deactivated = client.patch(
        f"/api/admin/users/{ordinary_id}/status",
        headers={"Authorization": "Bearer " + admin_token},
        json={"account_status": "deactivated"},
    )
    assert deactivated.status_code == 200

    blocked = client.post("/api/auth/login", json={
        "email": "ordinary@example.com",
        "password": "ordinary-password",
    })
    assert blocked.status_code == 403


def test_admin_activity_analytics_use_database_dates(client, app):
    from database import db
    from models import User

    with app.app_context():
        admin = User(name="Analytics Admin", email="analytics-admin@example.com", role="admin")
        admin.set_password("long-admin-password")
        db.session.add(admin)
        db.session.commit()

    response = client.post("/api/admin/auth/login", json={
        "email": "analytics-admin@example.com",
        "password": "long-admin-password",
    })
    headers = {"Authorization": "Bearer " + response.get_json()["access_token"]}
    assert client.get("/api/admin/analytics/visitors", headers=headers).status_code == 200
    assert client.get("/api/admin/analytics/activity", headers=headers).status_code == 200
    assert client.get("/api/health").get_json() == {
        "status": "ok",
        "database": "connected",
    }


def test_postgresql_database_url_normalization():
    from config import database_url_from_environment, normalize_database_url

    assert normalize_database_url("postgres://user:secret@host/db") == (
        "postgresql+psycopg://user:secret@host/db"
    )
    assert normalize_database_url("postgresql://user:secret@host/db?sslmode=require") == (
        "postgresql+psycopg://user:secret@host/db?sslmode=require"
    )
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        database_url_from_environment({"RENDER": "true"})


def test_production_requires_secrets_and_explicit_cors(monkeypatch):
    from app import create_app

    for key in ("SECRET_KEY", "JWT_SECRET_KEY", "CORS_ORIGINS"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(RuntimeError, match="must be configured"):
        create_app({"IS_PRODUCTION": True})

    monkeypatch.setenv("SECRET_KEY", "s" * 40)
    monkeypatch.setenv("JWT_SECRET_KEY", "j" * 40)
    monkeypatch.setenv("CORS_ORIGINS", "*")
    with pytest.raises(RuntimeError, match="CORS_ORIGINS"):
        create_app({
            "IS_PRODUCTION": True,
            "SECRET_KEY": "s" * 40,
            "JWT_SECRET_KEY": "j" * 40,
            "CORS_ORIGINS": "*",
        })


def test_schema_migration_preserves_existing_sqlite_user():
    from app import create_app
    from database import db
    from migrate_db import migrate
    from models import User
    from sqlalchemy import text

    migration_app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "JWT_SECRET_KEY": "migration-test-secret",
    })
    with migration_app.app_context():
        db.session.execute(text(
            'CREATE TABLE "user" ('
            "id INTEGER PRIMARY KEY, name VARCHAR(100) NOT NULL, "
            "email VARCHAR(255) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL, "
            "currency VARCHAR(3) NOT NULL, created_at DATETIME NOT NULL)"
        ))
        db.session.execute(text(
            'INSERT INTO "user" '
            "(id, name, email, password_hash, currency, created_at) "
            "VALUES (7, 'Existing', 'existing@example.com', 'hash', 'USD', "
            "'2025-01-01 00:00:00')"
        ))
        db.session.commit()

    migrate(migration_app)

    with migration_app.app_context():
        existing = db.session.get(User, 7)
        assert existing.name == "Existing"
        assert existing.email == "existing@example.com"
        assert existing.role == "user"
        assert existing.account_status == "active"
        assert existing.last_login_at is None
