from datetime import date
from types import SimpleNamespace

import pytest

from lifeledger_models.entities.deadline import Deadline
from lifeledger_services.deadline_service import DeadlineService
from lifeledger_services.rrule_engine import RecurrenceRule


class SessionStub:
    def __init__(self):
        self.added = []

    def add(self, entity):
        self.added.append(entity)

    def flush(self):
        pass

    def commit(self):
        pass


def _complete_deadline(start_date, recurrence_rule):
    deadline = Deadline(
        id="deadline-id",
        workspace_id="workspace-id",
        title="Renewal",
        due_date=start_date,
        recurrence_rule=recurrence_rule,
        status="upcoming",
        priority="medium",
        renewal_cost=0,
    )
    session = SessionStub()
    service = DeadlineService(session)
    service.deadline_repo = SimpleNamespace(
        get_by_id_scoped=lambda deadline_id, workspace_id: deadline
    )

    result = service.complete_deadline(deadline.id, deadline.workspace_id)
    return result, deadline, session


@pytest.mark.parametrize(
    ("start_date", "rule", "expected_date"),
    [
        (date(2026, 1, 1), "FREQ=DAILY;INTERVAL=3", date(2026, 1, 4)),
        (date(2026, 1, 1), "FREQ=WEEKLY;INTERVAL=2", date(2026, 1, 15)),
        (date(2026, 1, 31), "FREQ=MONTHLY", date(2026, 2, 28)),
        (date(2026, 1, 15), "FREQ=YEARLY;INTERVAL=2", date(2028, 1, 15)),
    ],
)
def test_completion_uses_rrule_for_next_occurrence(start_date, rule, expected_date):
    result, _, session = _complete_deadline(start_date, rule)

    assert result.due_date == expected_date
    assert len(session.added) == 5


@pytest.mark.parametrize(
    ("start_date", "rule"),
    [
        (date(2026, 1, 1), "FREQ=DAILY;COUNT=1"),
        (date(2026, 1, 1), "FREQ=DAILY;UNTIL=20260101"),
    ],
)
def test_completion_does_not_create_occurrence_past_rule_end(start_date, rule):
    result, deadline, session = _complete_deadline(start_date, rule)

    assert result is deadline
    assert deadline.status == "completed"
    assert session.added == []


def test_recurrence_rule_requires_frequency():
    with pytest.raises(ValueError, match="must include FREQ"):
        RecurrenceRule.from_string("INTERVAL=2")


@pytest.mark.parametrize(
    ("rule", "message"),
    [
        ("FREQ=DAILY;INTERVAL=0", "interval must be positive"),
        ("FREQ=DAILY;COUNT=0", "count must be positive"),
        ("FREQ=DAILY;UNTIL=20260231", "Invalid UNTIL value"),
    ],
)
def test_recurrence_rule_rejects_invalid_bounds(rule, message):
    with pytest.raises(ValueError, match=message):
        RecurrenceRule.from_string(rule)
