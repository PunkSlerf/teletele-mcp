"""AES-256-GCM encrypted local vault for Telegram sessions and API credentials.

Sessions live strictly inside the sidecar's private data directory encrypted with
a master key (stored in ~/.teletele-bot/sidecar/.vault.key with 0600 permissions
or injected by Electron safeStorage via TELETELE_VAULT_KEY). Agent processes
never receive the vault path or key.
"""

from __future__ import annotations

import base64
import hashlib
import os
from pathlib import Path
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class SessionVault:
    def __init__(self, vault_dir: Path, master_key_b64: Optional[str] = None) -> None:
        self.vault_dir = vault_dir
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.vault_dir, 0o700)
        except OSError:
            pass
        self._key = self._load_or_create_key(master_key_b64)
        self._aesgcm = AESGCM(self._key)

    def _load_or_create_key(self, master_key_b64: Optional[str]) -> bytes:
        raw_env = (
            master_key_b64
            or os.getenv("TELETELE_VAULT_KEY", "")
            or os.getenv("TELETELE_VAULT_SECRET", "")
        ).strip()
        if raw_env:
            try:
                decoded = base64.urlsafe_b64decode(raw_env.encode("ascii"))
                if len(decoded) == 32:
                    return decoded
            except Exception:
                pass
            return hashlib.sha256(raw_env.encode("utf-8")).digest()

        key_file = self.vault_dir / ".vault.key"
        if key_file.is_file():
            content = key_file.read_text(encoding="ascii").strip()
            decoded = base64.urlsafe_b64decode(content.encode("ascii"))
            if len(decoded) == 32:
                return decoded

        new_key = os.urandom(32)
        key_file.write_text(
            base64.urlsafe_b64encode(new_key).decode("ascii"),
            encoding="ascii",
        )
        try:
            os.chmod(key_file, 0o600)
        except OSError:
            pass
        return new_key

    def encrypt_str(self, plaintext: str) -> str:
        nonce = os.urandom(12)
        ct = self._aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return base64.urlsafe_b64encode(nonce + ct).decode("ascii")

    def decrypt_str(self, ciphertext_b64: str) -> str:
        raw = base64.urlsafe_b64decode(ciphertext_b64.encode("ascii"))
        nonce, ct = raw[:12], raw[12:]
        return self._aesgcm.decrypt(nonce, ct, None).decode("utf-8")
