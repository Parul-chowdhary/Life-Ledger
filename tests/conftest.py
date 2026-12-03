
"""
Pytest Shared Test Fixtures.
Uses an isolated temporary database for all tests.
"""

import pytest

from run_app import create_app
from lifeledger_core.config import settings
from lifeledger_models.entities.document import Document
from lifeledger_services.auth_service import AuthService


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    # Create a separate database for tests.
    test_dir = tmp_path_factory.mktemp("lifeledger_test")
    db_path = test_dir / "test.db"
    settings.database_url = f"sqlite:///{db_path.as_posix()}"

    app = create_app()
    app.config["TESTING"] = True

    with app.app_context():
        db_session = app.extensions["sqlalchemy_session"]()
        auth_service = AuthService(db_session)

        user = auth_service.user_repo.get_by_email("sarah@example.com")

        if not user:
            user, workspace = auth_service.register_user(
                email="sarah@example.com",
                password="Password123!",
                full_name="Sarah Jenkins",
                role="user",
            )
        else:
            workspace = auth_service.get_user_default_workspace(user.id)

        # Add the sample document required by the vault test.
        existing_doc = (
            db_session.query(Document)
            .filter_by(
                workspace_id=workspace.id,
                title="Geico Automobile Comprehensive Insurance",
            )
            .first()
        )

        if not existing_doc:
            db_session.add(
                Document(
                    workspace_id=workspace.id,
                    created_by=user.id,
                    title="Geico Automobile Comprehensive Insurance",
                    category="insurance",
                    issuing_authority="Geico Casualty Co.",
                    status="active",
                    is_ice_document=False,
                    renewal_cost=480.00,
                    auto_renew=False,
                )
            )
            db_session.commit()

        app.extensions["sqlalchemy_session"].remove()

    yield app

    app.extensions["sqlalchemy_session"].remove()
    app.extensions["sqlalchemy_engine"].dispose()


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client
