import hashlib
from types import SimpleNamespace

import lifeledger_core.crypto as crypto
from lifeledger_core.crypto import AESGCMCipher, TokenSigner


def test_cipher_uses_configured_master_encryption_key(monkeypatch):
    configured_key = "configured-master-encryption-key"
    monkeypatch.delenv("LIFELEDGER_MASTER_KEY", raising=False)
    monkeypatch.setattr(
        crypto,
        "settings",
        SimpleNamespace(master_encryption_key=configured_key),
    )

    cipher = AESGCMCipher()

    assert cipher.key == hashlib.sha256(configured_key.encode("utf-8")).digest()


def test_legacy_master_key_environment_override_is_preserved(monkeypatch):
    legacy_key = "legacy-master-key-override"
    monkeypatch.setenv("LIFELEDGER_MASTER_KEY", legacy_key)
    monkeypatch.setattr(
        crypto,
        "settings",
        SimpleNamespace(master_encryption_key="configured-master-encryption-key"),
    )

    cipher = AESGCMCipher()

    assert cipher.key == hashlib.sha256(legacy_key.encode("utf-8")).digest()


def test_token_signer_uses_configured_secret_key(monkeypatch):
    configured_key = "configured-signing-key"
    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.setattr(
        crypto,
        "settings",
        SimpleNamespace(secret_key=configured_key),
    )

    assert TokenSigner().secret == configured_key.encode("utf-8")


def test_legacy_signing_key_environment_override_is_preserved(monkeypatch):
    legacy_key = "legacy-signing-key-override"
    monkeypatch.setenv("SECRET_KEY", legacy_key)
    monkeypatch.setattr(
        crypto,
        "settings",
        SimpleNamespace(secret_key="configured-signing-key"),
    )

    assert TokenSigner().secret == legacy_key.encode("utf-8")
