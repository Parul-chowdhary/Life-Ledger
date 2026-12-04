from datetime import date, timedelta
from types import SimpleNamespace

from lifeledger_services.deadline_service import DeadlineService


class PaginatedDeadlineRepository:
    def __init__(self, deadlines):
        self.deadlines = deadlines
        self.offsets = []

    def list_by_workspace(self, _workspace_id, status=None, limit=100, offset=0):
        self.offsets.append(offset)
        return self.deadlines[offset : offset + limit]


class SessionStub:
    def __init__(self):
        self.commit_count = 0

    def commit(self):
        self.commit_count += 1


def test_status_sync_updates_all_pages_and_preserves_terminal_statuses():
    overdue_date = date.today() - timedelta(days=1)
    active_deadlines = [
        SimpleNamespace(status="upcoming", due_date=overdue_date)
        for _ in range(101)
    ]
    completed = SimpleNamespace(status="completed", due_date=overdue_date)
    dismissed = SimpleNamespace(status="dismissed", due_date=overdue_date)
    repository = PaginatedDeadlineRepository(
        [*active_deadlines, completed, dismissed]
    )
    session = SessionStub()
    service = DeadlineService(session)
    service.deadline_repo = repository

    service.sync_all_statuses("workspace-id")

    assert all(deadline.status == "overdue" for deadline in active_deadlines)
    assert completed.status == "completed"
    assert dismissed.status == "dismissed"
    assert repository.offsets == [0, 100]
    assert session.commit_count == 1
