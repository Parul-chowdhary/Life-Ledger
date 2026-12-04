import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from lifeledger_models.base import Base
from lifeledger_models.entities.workspace import Workspace
from lifeledger_repositories.audit_repository import AuditRepository
from lifeledger_repositories.base import BaseRepository
from lifeledger_repositories.deadline_repository import DeadlineRepository
from lifeledger_repositories.document_repository import DocumentRepository


@pytest.fixture
def db_session(tmp_path):
    engine = create_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    engine.dispose()


@pytest.mark.parametrize(
    ("repository", "method", "args", "kwargs", "message"),
    [
        pytest.param(
            lambda: BaseRepository(None, Workspace),
            "list_all",
            (),
            {"limit": -1},
            "limit",
        ),
        pytest.param(
            lambda: BaseRepository(None, Workspace),
            "list_all",
            (),
            {"offset": -1},
            "offset",
        ),
        pytest.param(
            lambda: DocumentRepository(None),
            "list_by_workspace",
            ("workspace-id",),
            {"limit": -1},
            "limit",
        ),
        pytest.param(
            lambda: DocumentRepository(None),
            "list_by_workspace",
            ("workspace-id",),
            {"offset": -1},
            "offset",
        ),
        pytest.param(
            lambda: DeadlineRepository(None),
            "list_by_workspace",
            ("workspace-id",),
            {"limit": -1},
            "limit",
        ),
        pytest.param(
            lambda: DeadlineRepository(None),
            "list_by_workspace",
            ("workspace-id",),
            {"offset": -1},
            "offset",
        ),
        pytest.param(
            lambda: AuditRepository(None),
            "list_recent",
            (),
            {"limit": -1},
            "limit",
        ),
    ],
)
def test_repositories_reject_negative_pagination(repository, method, args, kwargs, message):
    with pytest.raises(ValueError, match=f"{message} must be non-negative"):
        getattr(repository(), method)(*args, **kwargs)


def test_list_all_preserves_valid_pagination(db_session):
    db_session.add_all(
        [
            Workspace(id="workspace-1", name="One", owner_id="owner-1"),
            Workspace(id="workspace-2", name="Two", owner_id="owner-2"),
        ]
    )
    db_session.commit()
    repository = BaseRepository(db_session, Workspace)

    results = repository.list_all(limit=1, offset=1)

    assert len(results) == 1
