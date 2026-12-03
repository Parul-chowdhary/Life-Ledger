import io

import pytest

from lifeledger_core.config import settings
from lifeledger_services.auth_service import AuthService
from run_app import create_app


@pytest.fixture
def upload_client(tmp_path, monkeypatch):
    database_path = tmp_path / "lifeledger-test.db"
    storage_path = tmp_path / "storage"
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{database_path.as_posix()}")
    monkeypatch.setattr(settings, "storage_local_dir", str(storage_path))

    app = create_app()
    app.config["TESTING"] = True
    with app.app_context():
        session = app.extensions["sqlalchemy_session"]()
        AuthService(session).register_user(
            "upload-test@example.com",
            "ValidPassword123!",
            "Upload Test",
        )

    client = app.test_client()
    login_response = client.post(
        "/auth/login",
        data={"email": "upload-test@example.com", "password": "ValidPassword123!"},
    )
    assert login_response.status_code == 302

    yield client, storage_path

    app.extensions["sqlalchemy_session"].remove()
    app.extensions["sqlalchemy_engine"].dispose()


@pytest.mark.parametrize(
    ("expiry_date", "renewal_cost", "message"),
    [
        ("2026-02-31", "12.50", b"Expiry date must use YYYY-MM-DD format"),
        ("2026-02-28", "not-a-number", b"Renewal cost must be a number"),
    ],
)
def test_upload_rejects_invalid_metadata_before_storing_file(
    upload_client, expiry_date, renewal_cost, message
):
    client, storage_path = upload_client

    response = client.post(
        "/vault/upload",
        data={
            "title": "Test policy",
            "expiry_date": expiry_date,
            "renewal_cost": renewal_cost,
            "file": (io.BytesIO(b"document payload"), "policy.pdf"),
        },
        follow_redirects=True,
    )

    assert message in response.data
    assert not storage_path.exists()
