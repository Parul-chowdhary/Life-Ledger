import json
from datetime import date, datetime, timezone

from lifeledger_models.entities.document import Document


def test_model_to_dict_serializes_dates_and_datetimes_as_iso_strings():
    document = Document(
        workspace_id="workspace-id",
        title="Passport",
        category="identity",
        issue_date=date(2026, 1, 15),
        expiry_date=date(2036, 1, 15),
    )
    document.created_at = datetime(2026, 1, 15, 10, 30, tzinfo=timezone.utc)

    data = document.to_dict()

    assert data["issue_date"] == "2026-01-15"
    assert data["expiry_date"] == "2036-01-15"
    assert data["created_at"] == "2026-01-15T10:30:00+00:00"
    json.dumps(data)
