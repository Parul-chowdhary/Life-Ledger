import hashlib
from types import SimpleNamespace

import lifeledger_core.crypto as crypto
from lifeledger_core.crypto import AESGCMCipher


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
