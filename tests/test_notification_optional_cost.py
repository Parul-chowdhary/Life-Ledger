import pytest

from lifeledger_services.notification_service import NotificationService


@pytest.mark.parametrize(
    ("cost", "expected"),
    [(12.5, "$12.50"), (None, "Not provided")],
)
def test_email_rendering_handles_optional_cost(cost, expected):
    html = NotificationService.render_email_html(
        deadline_title="Renewal",
        due_date_str="2027-01-01",
        days_left=30,
        cost=cost,
    )

    assert f"Estimated Cost:</strong> {expected}" in html
