from datetime import date, timedelta
from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from lifeledger_services.analytics_service import AnalyticsService


def test_cashflow_forecast_excludes_completed_and_dismissed_deadlines():
    due_date = date.today() + timedelta(days=5)
    deadlines = [
        SimpleNamespace(status="upcoming", due_date=due_date, renewal_cost=25.0),
        SimpleNamespace(status="completed", due_date=due_date, renewal_cost=100.0),
        SimpleNamespace(status="dismissed", due_date=due_date, renewal_cost=50.0),
    ]
    engine = create_engine("sqlite://")
    with Session(engine) as session:
        service = AnalyticsService(session)
        service.deadline_repo = SimpleNamespace(
            list_by_workspace=lambda workspace_id, status=None: deadlines
        )

        forecast = service.get_12_month_cashflow_forecast("workspace-1")
    engine.dispose()

    due_month = f"{due_date.year}-{due_date.month:02d}"
    bucket = next(month for month in forecast if month["key"] == due_month)
    assert bucket["amount"] == 25.0
