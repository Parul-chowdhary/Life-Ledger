from datetime import date, timedelta
from types import SimpleNamespace

from lifeledger_services.analytics_service import AnalyticsService


def _service_with_docs_and_deadlines(documents, deadlines):
    service = AnalyticsService(None)
    service.doc_repo = SimpleNamespace(list_by_workspace=lambda _workspace_id: documents)
    service.deadline_repo = SimpleNamespace(
        list_by_workspace=lambda _workspace_id, status=None: deadlines
    )
    service.asset_repo = SimpleNamespace(list_by_workspace=lambda _workspace_id: [])
    return service


def test_health_score_penalizes_overdue_deadlines_without_documents():
    overdue_deadline = SimpleNamespace(
        status="overdue",
        due_date=date.today() - timedelta(days=1),
        renewal_cost=100.0,
    )
    service = _service_with_docs_and_deadlines([], [overdue_deadline])

    metrics = service.get_dashboard_metrics("workspace-id")

    assert metrics["health_score"] == 85


def test_health_score_remains_perfect_when_no_documents_or_overdue_deadlines():
    service = _service_with_docs_and_deadlines([], [])

    metrics = service.get_dashboard_metrics("workspace-id")

    assert metrics["health_score"] == 100
