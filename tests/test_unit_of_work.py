import pytest

from lifeledger_repositories.base import UnitOfWork


class SessionStub:
    def __init__(self, commit_error=None):
        self.commit_error = commit_error
        self.events = []

    def commit(self):
        self.events.append("commit")
        if self.commit_error:
            raise self.commit_error

    def rollback(self):
        self.events.append("rollback")

    def close(self):
        self.events.append("close")


def test_unit_of_work_commits_and_closes_session():
    session = SessionStub()

    with UnitOfWork(lambda: session):
        pass

    assert session.events == ["commit", "close"]


def test_unit_of_work_rolls_back_and_closes_after_body_error():
    session = SessionStub()

    with pytest.raises(ValueError, match="operation failed"):
        with UnitOfWork(lambda: session):
            raise ValueError("operation failed")

    assert session.events == ["rollback", "close"]


def test_unit_of_work_rolls_back_and_closes_after_commit_error():
    session = SessionStub(commit_error=RuntimeError("commit failed"))

    with pytest.raises(RuntimeError, match="commit failed"):
        with UnitOfWork(lambda: session):
            pass

    assert session.events == ["commit", "rollback", "close"]
