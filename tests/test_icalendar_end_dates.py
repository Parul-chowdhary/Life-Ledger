from datetime import date
from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from lifeledger_services.deadline_service import (
    DeadlineService,
    _format_icalendar_date_range,
)


def _export_deadline(deadline):
    engine = create_engine("sqlite://")
    try:
        with Session(engine) as session:
            service = DeadlineService(session)
            service.deadline_repo = SimpleNamespace(
                list_by_workspace=lambda workspace_id, status=None: [deadline]
            )
            return service.export_icalendar("workspace-1")
    finally:
        engine.dispose()


def test_ical_export_one_day_all_day_deadline_uses_exclusive_end():
    deadline = SimpleNamespace(
        id="deadline-1",
        due_date=date(2027, 4, 5),
        title="Policy renewal",
        priority="medium",
        renewal_cost=12.5,
        status="upcoming",
    )

    calendar = _export_deadline(deadline)

    assert "DTSTART;VALUE=DATE:20270405" in calendar
    assert "DTEND;VALUE=DATE:20270406" in calendar
    assert "SUMMARY:Policy renewal" in calendar
    assert "DESCRIPTION:Priority: MEDIUM\\nCost: $12.50" in calendar
    assert "STATUS:CONFIRMED" in calendar


def test_ical_date_range_keeps_multiple_all_day_dates_inclusive():
    assert _format_icalendar_date_range(date(2027, 4, 5), date(2027, 4, 7)) == [
        "DTSTART;VALUE=DATE:20270405",
        "DTEND;VALUE=DATE:20270408",
    ]


def test_ical_export_completed_status_remains_unchanged():
    deadline = SimpleNamespace(
        id="deadline-2",
        due_date=date(2027, 4, 5),
        title="Completed obligation",
        priority="low",
        renewal_cost=0.0,
        status="completed",
    )

    calendar = _export_deadline(deadline)

    assert "STATUS:COMPLETED" in calendar
    assert "DTEND;VALUE=DATE:20270406" in calendar
