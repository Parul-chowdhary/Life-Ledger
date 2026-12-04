from datetime import date
from types import SimpleNamespace

from lifeledger_services.deadline_service import DeadlineService


class PaginatedDeadlineRepository:
    def __init__(self, deadlines):
        self.deadlines = deadlines
        self.offsets = []

    def list_by_workspace(self, _workspace_id, status=None, limit=100, offset=0):
        self.offsets.append(offset)
        return self.deadlines[offset : offset + limit]


def test_ical_export_includes_deadlines_after_first_page():
    deadlines = [
        SimpleNamespace(
            id=f"deadline-{index}",
            due_date=date(2027, 4, 5),
            title=f"Renewal {index}",
            priority="medium",
            renewal_cost=12.5,
            status="upcoming",
        )
        for index in range(101)
    ]
    repository = PaginatedDeadlineRepository(deadlines)
    service = DeadlineService(None)
    service.deadline_repo = repository

    calendar = service.export_icalendar("workspace-id")

    assert calendar.count("BEGIN:VEVENT") == 101
    assert "UID:lifeledger-dl-deadline-100@lifeledger.internal" in calendar
    assert repository.offsets == [0, 100]
