import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from lifeledger_models.base import Base
from lifeledger_models.entities.workspace import Workspace
from lifeledger_repositories.base import BaseRepository


@pytest.fixture
def db_session(tmp_path):
    engine = create_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()
    engine.dispose()


def test_list_all_rejects_negative_limit_or_offset(db_session):
    repository = BaseRepository(db_session, Workspace)

    with pytest.raises(ValueError, match="limit must be non-negative"):
        repository.list_all(limit=-1)

    with pytest.raises(ValueError, match="offset must be non-negative"):
        repository.list_all(offset=-1)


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
