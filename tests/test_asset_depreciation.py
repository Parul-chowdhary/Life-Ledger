from datetime import date

from lifeledger_models.entities.asset import Asset
from lifeledger_services.asset_service import AssetService


def test_future_purchase_date_does_not_increase_asset_value():
    asset = Asset(
        name="New appliance",
        purchase_price=1200.0,
        purchase_date=date(2026, 12, 4),
    )

    result = AssetService(None).calculate_depreciation(
        asset,
        current_date=date(2026, 1, 1),
    )

    assert result["current_value"] == 1200.0
    assert result["annual_depreciation"] == 240.0
