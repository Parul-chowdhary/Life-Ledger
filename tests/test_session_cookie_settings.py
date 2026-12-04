from types import SimpleNamespace

import pytest

import lifeledger_web.controllers.web_controller as controller


class SessionStub:
    def commit(self):
        pass


class AuthServiceStub:
    def __init__(self, session):
        pass

    def authenticate(self, email, password, ip=None, ua=None):
        return (
            SimpleNamespace(id="user-id", full_name="Test Owner"),
            SimpleNamespace(id="session-id", token="session-token"),
        )

    def logout(self, token):
        pass


class AuditRepositoryStub:
    def __init__(self, session):
        pass

    def log_event(self, **kwargs):
        pass


def stub_authentication_dependencies(monkeypatch, app_env):
    monkeypatch.setattr(controller, "settings", SimpleNamespace(app_env=app_env))
    monkeypatch.setattr(controller, "get_db_session", SessionStub)
    monkeypatch.setattr(controller, "AuthService", AuthServiceStub)
    monkeypatch.setattr(controller, "AuditRepository", AuditRepositoryStub)


@pytest.mark.parametrize(
    ("app_env", "secure_expected"),
    [("production", True), ("development", False)],
)
def test_login_session_cookie_secure_flag(client, monkeypatch, app_env, secure_expected):
    stub_authentication_dependencies(monkeypatch, app_env)

    response = client.post(
        "/auth/login",
        data={"email": "owner@example.com", "password": "password"},
    )

    cookie_header = response.headers["Set-Cookie"]
    assert ("; Secure" in cookie_header) == secure_expected


def test_logout_clears_production_cookie_with_secure_flag(client, monkeypatch):
    stub_authentication_dependencies(monkeypatch, "production")
    client.set_cookie("lifeledger_session", "session-token")

    response = client.get("/auth/logout")

    assert "; Secure" in response.headers["Set-Cookie"]
