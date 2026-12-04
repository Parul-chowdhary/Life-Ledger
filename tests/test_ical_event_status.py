from datetime import date
from types import SimpleNamespace

import pytest

from lifeledger_services.deadline_service import DeadlineService


@pytest.mark.parametrize(
    ("deadline_status", "ical_status"),
    [
        ("upcoming", "CONFIRMED"),
        ("overdue", "CONFIRMED"),
        ("completed", "CONFIRMED"),
        ("dismissed", "CANCELLED"),
    ],
)
def test_ical_export_uses_valid_event_status_values(deadline_status, ical_status):
    deadline = SimpleNamespace(
        id="deadline-id",
        due_date=date(2027, 4, 5),
        title="Policy renewal",
        priority="medium",
        renewal_cost=12.5,
        status=deadline_status,
    )
    service = DeadlineService(None)
    service.deadline_repo = SimpleNamespace(
        list_by_workspace=lambda _workspace_id, status=None: [deadline]
    )

    calendar = service.export_icalendar("workspace-id")

    assert f"STATUS:{ical_status}" in calendar
    assert "STATUS:COMPLETED" not in calendar
