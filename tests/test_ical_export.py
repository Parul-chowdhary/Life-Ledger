from datetime import date
from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from lifeledger_services.deadline_service import DeadlineService


def test_ical_export_escapes_text_delimiters_and_newlines():
    deadline = SimpleNamespace(
        id="deadline-1",
        due_date=date(2027, 4, 5),
        title="Policy; Annual, renewal\r\nBEGIN:VEVENT",
        priority="medium",
        renewal_cost=12.5,
        status="upcoming",
    )
    engine = create_engine("sqlite://")
    with Session(engine) as session:
        service = DeadlineService(session)
        service.deadline_repo = SimpleNamespace(
            list_by_workspace=lambda workspace_id, status=None: [deadline]
        )
        calendar = service.export_icalendar("workspace-1")
    engine.dispose()

    assert r"SUMMARY:Policy\; Annual\, renewal\nBEGIN:VEVENT" in calendar
    assert calendar.count("\r\nBEGIN:VEVENT\r\n") == 1
