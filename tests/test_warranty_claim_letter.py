from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from lifeledger_services.asset_service import AssetService


def _generate_claim_letter(expiry_date):
    asset = SimpleNamespace(
        name="Laptop",
        manufacturer="Example",
        model_number="Model 1",
        serial_number="Serial 1",
        purchase_date=None,
        warranty_expiry_date=expiry_date,
    )
    service = AssetService(None)
    service.asset_repo = SimpleNamespace(get_by_id_scoped=lambda *_: asset)

    return service.generate_warranty_claim_letter(
        asset_id="asset-id",
        workspace_id="workspace-id",
        claimant_name="Test Owner",
        defect_description="The screen flickers.",
    )


@pytest.mark.parametrize("day_offset", [-1, 30])
def test_claim_letter_describes_recorded_warranty_coverage(day_offset):
    expiry_date = date.today() + timedelta(days=day_offset)
    letter = _generate_claim_letter(expiry_date)
    expected_status = (
        "The recorded warranty expired on"
        if day_offset < 0
        else "The recorded warranty is listed through"
    )

    expected_statement = f"{expected_status} {expiry_date.strftime('%B %d, %Y')}."
    assert expected_statement in letter["letter_body"]
    assert "currently within its valid warranty protection period" not in letter["letter_body"]


def test_claim_letter_does_not_assume_coverage_when_expiry_is_missing():
    letter = _generate_claim_letter(None)

    assert "No warranty expiry date is recorded" in letter["letter_body"]
    assert "currently within its valid warranty protection period" not in letter["letter_body"]
