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
