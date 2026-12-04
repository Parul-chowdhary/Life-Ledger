from datetime import date
from types import SimpleNamespace

import lifeledger_api.v1.api as api


def test_complete_deadline_requires_authenticated_session(client, monkeypatch):
    class AuthServiceStub:
        def __init__(self, session):
            pass

        def validate_session(self, token):
            return None

    monkeypatch.setattr(api, "get_db", lambda: object())
    monkeypatch.setattr(api, "AuthService", AuthServiceStub)

    response = client.patch("/api/v1/deadlines/deadline-id/complete")

    assert response.status_code == 401
    assert response.json == {"error": "Authentication required"}


def test_complete_deadline_is_scoped_to_authenticated_workspace(client, monkeypatch):
    workspace_ids = []

    class AuthServiceStub:
        def __init__(self, session):
            pass

        def validate_session(self, token):
            assert token == "valid-session"
            return SimpleNamespace(id="authenticated-user")

        def get_user_default_workspace(self, user_id):
            assert user_id == "authenticated-user"
            return SimpleNamespace(id="user-workspace")

    class DeadlineRepositoryStub:
        def __init__(self, session):
            pass

        def get_by_id_scoped(self, deadline_id, workspace_id):
            workspace_ids.append(workspace_id)
            assert deadline_id == "deadline-id"
            return SimpleNamespace(id=deadline_id, workspace_id=workspace_id)

    class DeadlineServiceStub:
        def __init__(self, session):
            pass

        def complete_deadline(self, deadline_id, workspace_id):
            assert workspace_id == "user-workspace"
            return SimpleNamespace(due_date=date(2027, 1, 15))

    monkeypatch.setattr(api, "get_db", lambda: object())
    monkeypatch.setattr(api, "AuthService", AuthServiceStub)
    monkeypatch.setattr(api, "DeadlineRepository", DeadlineRepositoryStub)
    monkeypatch.setattr(api, "DeadlineService", DeadlineServiceStub)
    client.set_cookie("lifeledger_session", "valid-session")

    response = client.patch("/api/v1/deadlines/deadline-id/complete")

    assert response.status_code == 200
    assert response.json == {
        "success": True,
        "deadline_id": "deadline-id",
        "status": "completed",
        "next_occurrence": "2027-01-15",
    }
    assert workspace_ids == ["user-workspace"]
