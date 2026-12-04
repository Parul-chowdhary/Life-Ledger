from datetime import date, timedelta
from types import SimpleNamespace

from lifeledger_services.asset_service import AssetService


def test_warranty_elapsed_percentage_uses_actual_coverage_dates():
    purchase_date = date(2026, 1, 1)
    asset = SimpleNamespace(
        purchase_date=purchase_date,
        warranty_expiry_date=date(2027, 1, 1),
    )

    status = AssetService(None).calculate_warranty_status(
        asset,
        current_date=purchase_date + timedelta(days=100),
    )

    assert status["status"] == "active"
    assert status["percent_elapsed"] == 27


def test_warranty_elapsed_percentage_is_unknown_without_purchase_date():
    asset = SimpleNamespace(
        purchase_date=None,
        warranty_expiry_date=date.today() + timedelta(days=365),
    )

    status = AssetService(None).calculate_warranty_status(asset)

    assert status["status"] == "active"
    assert status["percent_elapsed"] is None


def test_expired_warranty_is_fully_elapsed_even_without_purchase_date():
    asset = SimpleNamespace(
        purchase_date=None,
        warranty_expiry_date=date.today() - timedelta(days=1),
    )

    status = AssetService(None).calculate_warranty_status(asset)

    assert status["status"] == "expired"
    assert status["percent_elapsed"] == 100
