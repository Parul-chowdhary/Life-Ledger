from datetime import date

import lifeledger_services.appliance_catalog as appliance_catalog


def test_lifespan_estimate_defaults_to_current_year(monkeypatch):
    class FixedDate:
        @classmethod
        def today(cls):
            return date(2027, 1, 1)

    monkeypatch.setattr(appliance_catalog, "date", FixedDate)

    estimate = appliance_catalog.ApplianceCatalog.estimate_remaining_lifespan(
        "laptop computer",
        purchase_year=2026,
    )

    assert estimate["current_age_years"] == 1
    assert estimate["remaining_years"] == 4


def test_lifespan_estimate_keeps_explicit_reference_year():
    estimate = appliance_catalog.ApplianceCatalog.estimate_remaining_lifespan(
        "laptop computer",
        purchase_year=2026,
        current_year=2030,
    )

    assert estimate["current_age_years"] == 4
