from datetime import date
from types import SimpleNamespace

import pytest

from lifeledger_services.asset_service import AssetService


@pytest.mark.parametrize("useful_life_years", [0, -1])
def test_depreciation_rejects_nonpositive_useful_life(useful_life_years):
    asset = SimpleNamespace(
        purchase_price=1200.0,
        purchase_date=date(2024, 1, 1),
    )

    with pytest.raises(ValueError, match="useful_life_years must be positive"):
        AssetService(None).calculate_depreciation(
            asset,
            useful_life_years=useful_life_years,
        )
