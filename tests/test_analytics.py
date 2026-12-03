import csv
import io
from datetime import date
from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from lifeledger_services.analytics_service import AnalyticsService


def test_export_csv_preserves_special_characters_in_cells():
    document = SimpleNamespace(
        id="doc-1",
        title='Policy, "Premium"\nAnnual',
        category="insurance",
        issue_date=None,
        expiry_date=date(2027, 4, 5),
        issuing_authority='Issuer, "North"\nDivision',
        status="active",
        renewal_cost=12.5,
        auto_renew=False,
    )
    engine = create_engine("sqlite://")
    with Session(engine) as session:
        service = AnalyticsService(session)
        service.doc_repo = SimpleNamespace(list_by_workspace=lambda workspace_id: [document])

        rows = list(csv.reader(io.StringIO(service.export_csv("workspace-1"))))
    engine.dispose()

    assert rows[0] == [
        "ID",
        "Title",
        "Category",
        "IssueDate",
        "ExpiryDate",
        "IssuingAuthority",
        "Status",
        "RenewalCost",
        "AutoRenew",
    ]
    assert rows[1] == [
        "doc-1",
        'Policy, "Premium"\nAnnual',
        "insurance",
        "",
        "2027-04-05",
        'Issuer, "North"\nDivision',
        "active",
        "12.5",
        "False",
    ]
