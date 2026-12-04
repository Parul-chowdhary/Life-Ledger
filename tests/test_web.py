"""
Web and REST API Endpoint Tests.
Verifies HTTP endpoints, session auth cookies, dashboard view rendering,
vault filtering, and iCalendar feed export.
"""
import pytest


def test_ical_export_requires_authenticated_session(client):
    response = client.get("/api/v1/deadlines/ical")

    assert response.status_code == 401
    assert response.json == {"error": "Authentication required"}


def test_ical_export_uses_authenticated_users_workspace(client, monkeypatch):
    from types import SimpleNamespace

    import lifeledger_api.v1.api as api

    exported_workspace_ids = []

    class AuthServiceStub:
        def __init__(self, session):
            pass

        def validate_session(self, token):
            assert token == "valid-session"
            return SimpleNamespace(id="authenticated-user")

        def get_user_default_workspace(self, user_id):
            assert user_id == "authenticated-user"
            return SimpleNamespace(id="user-workspace")

    class DeadlineServiceStub:
        def __init__(self, session):
            pass

        def export_icalendar(self, workspace_id):
            exported_workspace_ids.append(workspace_id)
            return "BEGIN:VCALENDAR\r\nEND:VCALENDAR"

    class SessionStub:
        def query(self, model):
            return self

        def first(self):
            return SimpleNamespace(id="unrelated-first-workspace")

    monkeypatch.setattr(api, "get_db", SessionStub)
    monkeypatch.setattr(api, "AuthService", AuthServiceStub)
    monkeypatch.setattr(api, "DeadlineService", DeadlineServiceStub)
    client.set_cookie("lifeledger_session", "valid-session")

    response = client.get("/api/v1/deadlines/ical")

    assert response.status_code == 200
    assert exported_workspace_ids == ["user-workspace"]


def test_landing_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Never Lose a Document" in response.data


def test_auth_login_workflow(client):
    # Log in as demo user seeded previously
    resp = client.post(
        "/auth/login",
        data={"email": "sarah@example.com", "password": "Password123!"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Lifecycle Intelligence Cockpit" in resp.data


def test_dashboard_authenticated(client):
    # Login first
    client.post("/auth/login", data={"email": "sarah@example.com", "password": "Password123!"})
    
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    assert b"ACTIVE RECORDS" in resp.data
    assert b"VAULT HEALTH SCORE" in resp.data


def test_vault_view(client):
    client.post("/auth/login", data={"email": "sarah@example.com", "password": "Password123!"})
    
    resp = client.get("/vault")
    assert resp.status_code == 200
    assert b"Encrypted Document Vault" in resp.data
    assert b"Geico Automobile Comprehensive Insurance" in resp.data


def test_deadlines_and_ical_export(client):
    client.post("/auth/login", data={"email": "sarah@example.com", "password": "Password123!"})

    resp = client.get("/deadlines")
    assert resp.status_code == 200
    assert b"Deadline" in resp.data and b"Renewal Intelligence" in resp.data

    # Test iCal export
    resp_ical = client.get("/api/v1/deadlines/ical")
    assert resp_ical.status_code == 200
    assert b"BEGIN:VCALENDAR" in resp_ical.data


def test_api_ping_and_docs(client):
    ping_resp = client.get("/api/v1/ping")
    assert ping_resp.status_code == 200
    assert ping_resp.json["status"] == "healthy"

    docs_resp = client.get("/api/v1/docs")
    assert docs_resp.status_code == 200
    assert "openapi" in docs_resp.json
    ical_operation = docs_resp.json["paths"]["/api/v1/deadlines/ical"]["get"]
    assert ical_operation["security"] == [{"sessionCookie": []}]
    security_schemes = docs_resp.json["components"]["securitySchemes"]
    assert security_schemes["sessionCookie"]["name"] == "lifeledger_session"
