from types import SimpleNamespace

import pytest
from flask import Flask

import lifeledger_web.controllers.web_controller as controller
from lifeledger_core.exceptions import AuthorizationError
from lifeledger_services.admin_service import AdminService


class SessionStub:
    def __init__(self, active_admin_count):
        self.active_admin_count = active_admin_count
        self.commits = 0

    def scalar(self, statement):
        return self.active_admin_count

    def commit(self):
        self.commits += 1


class AuditRepositoryStub:
    def __init__(self):
        self.events = []

    def log_event(self, **event):
        self.events.append(event)


@pytest.mark.parametrize("active_admin_count", [0, 1])
def test_last_active_admin_cannot_be_deactivated(active_admin_count):
    admin = SimpleNamespace(id="admin-id", role="admin", is_active=True)
    session = SessionStub(active_admin_count)
    service = AdminService(session)
    service.user_repo = SimpleNamespace(get_by_id=lambda _user_id: admin)
    service.audit_repo = AuditRepositoryStub()

    with pytest.raises(AuthorizationError, match="last active administrator"):
        service.set_user_status("admin-id", False, "actor-id")

    assert admin.is_active is True
    assert session.commits == 0
    assert service.audit_repo.events == []


def test_an_admin_can_be_deactivated_when_another_admin_remains():
    admin = SimpleNamespace(id="admin-id", role="admin", is_active=True)
    session = SessionStub(active_admin_count=2)
    service = AdminService(session)
    service.user_repo = SimpleNamespace(get_by_id=lambda _user_id: admin)
    service.audit_repo = AuditRepositoryStub()

    result = service.set_user_status("admin-id", False, "actor-id")

    assert result is admin
    assert admin.is_active is False
    assert session.commits == 1
    assert len(service.audit_repo.events) == 1


def test_admin_route_flashes_last_admin_error(monkeypatch):
    admin = SimpleNamespace(id="admin-id", role="admin", is_active=True, full_name="Admin")

    class AdminServiceStub:
        def __init__(self, session):
            self.user_repo = SimpleNamespace(get_by_id=lambda _user_id: admin)

        def set_user_status(self, user_id, is_active, actor_user_id):
            raise AuthorizationError("Cannot deactivate the last active administrator")

    app = Flask(__name__)
    app.secret_key = "test-secret"
    app.register_blueprint(controller.web_bp)
    monkeypatch.setattr(controller, "get_current_user", lambda: admin)
    monkeypatch.setattr(controller, "get_db_session", lambda: object())
    monkeypatch.setattr(controller, "AdminService", AdminServiceStub)
    client = app.test_client()

    response = client.post("/admin/users/admin-id/toggle")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin")
    with client.session_transaction() as session:
        assert ("danger", "Cannot deactivate the last active administrator") in session["_flashes"]
