import pytest
from pydantic import ValidationError

from lifeledger_core.config import LifeLedgerSettings


def test_development_settings_allow_builtin_keys():
    settings = LifeLedgerSettings(_env_file=None, app_env="development")

    assert settings.debug


def test_production_settings_reject_debug_mode():
    with pytest.raises(ValidationError, match="debug must be disabled in production"):
        LifeLedgerSettings(_env_file=None, app_env="production")


def test_production_settings_reject_builtin_keys():
    with pytest.raises(ValidationError, match="secret_key must be configured"):
        LifeLedgerSettings(_env_file=None, app_env="production", debug=False)


def test_production_settings_reject_builtin_encryption_key():
    with pytest.raises(ValidationError, match="master_encryption_key must be configured"):
        LifeLedgerSettings(
            _env_file=None,
            app_env="production",
            debug=False,
            secret_key="custom-application-signing-key",
        )


def test_production_settings_accept_custom_keys_with_debug_disabled():
    settings = LifeLedgerSettings(
        _env_file=None,
        app_env="production",
        debug=False,
        secret_key="custom-application-signing-key",
        master_encryption_key="custom-master-encryption-key",
    )

    assert settings.app_env == "production"
