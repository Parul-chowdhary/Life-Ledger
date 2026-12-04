from datetime import date
from types import SimpleNamespace

from lifeledger_services.analytics_service import AnalyticsService


class PaginatedRepository:
    def __init__(self, records):
        self.records = records
        self.offsets = []

    def list_by_workspace(self, _workspace_id, limit=100, offset=0, **_filters):
        self.offsets.append(offset)
        return self.records[offset : offset + limit]


def test_dashboard_and_category_metrics_read_all_document_pages():
    documents = [
        SimpleNamespace(category="bill", expiry_date=date.today())
        for _ in range(101)
    ]
    service = AnalyticsService(None)
    service.doc_repo = PaginatedRepository(documents)
    service.deadline_repo = PaginatedRepository([])
    service.asset_repo = SimpleNamespace(list_by_workspace=lambda _workspace_id: [])

    metrics = service.get_dashboard_metrics("workspace-id")
    categories = service.get_category_distribution("workspace-id")

    assert metrics["total_documents"] == 101
    assert categories == [{"category": "Bill", "count": 101, "percentage": 100.0}]
    assert service.doc_repo.offsets == [0, 100, 0, 100]


def test_cashflow_forecast_reads_all_deadline_pages():
    today = date.today()
    month = today.month % 12 + 1
    year = today.year + (today.month // 12)
    deadline_date = date(year, month, 1)
    deadlines = [
        SimpleNamespace(status="upcoming", due_date=deadline_date, renewal_cost=1.0)
        for _ in range(101)
    ]
    service = AnalyticsService(None)
    service.deadline_repo = PaginatedRepository(deadlines)

    forecast = service.get_12_month_cashflow_forecast("workspace-id")

    month_forecast = next(item for item in forecast if item["key"] == f"{year}-{month:02d}")
    assert month_forecast["amount"] == 101.0
    assert service.deadline_repo.offsets == [0, 100]
