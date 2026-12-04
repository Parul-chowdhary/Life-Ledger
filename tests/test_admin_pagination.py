import pytest

from lifeledger_services.admin_service import AdminService


@pytest.mark.parametrize(
    ("limit", "offset", "message"),
    [
        (-1, 0, "limit"),
        (10, -1, "offset"),
    ],
)
def test_admin_user_listing_rejects_negative_pagination(limit, offset, message):
    with pytest.raises(ValueError, match=f"{message} must be non-negative"):
        AdminService(None).list_users(limit=limit, offset=offset)
