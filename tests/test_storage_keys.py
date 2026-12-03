import pytest

from lifeledger_core.exceptions import ValidationError
from lifeledger_services.storage_service import StorageService


@pytest.mark.parametrize(
    "storage_key",
    ["../../outside", "..\\..\\outside", "", "g" * 16 + "_" + "0" * 16],
)
def test_invalid_storage_keys_are_rejected_before_path_access(tmp_path, storage_key):
    storage_dir = tmp_path / "vault_storage"
    service = StorageService(base_dir=str(storage_dir))

    with pytest.raises(ValidationError, match="Invalid storage key"):
        service.retrieve_file(storage_key, "00")
    with pytest.raises(ValidationError, match="Invalid storage key"):
        service.delete_file(storage_key)

    assert list(storage_dir.iterdir()) == []
