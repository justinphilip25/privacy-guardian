"""Cryptographic helpers for the Privacy Vault (zero-knowledge)."""
import os
import base64
import hashlib
import gc
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITERATIONS = 600_000


def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a Fernet key from password + salt using PBKDF2 (slow by design)."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def new_salt() -> bytes:
    return os.urandom(16)


def encrypt(data: bytes, key: bytes) -> bytes:
    return Fernet(key).encrypt(data)


def decrypt(token: bytes, key: bytes) -> bytes:
    return Fernet(key).decrypt(token)


def secure_clear(obj):
    """Best-effort clear of sensitive in-memory data."""
    try:
        if isinstance(obj, (str, bytes, bytearray)):
            if isinstance(obj, str):
                obj = bytearray(obj.encode())
            for i in range(len(obj)):
                obj[i] = 0
    except Exception:
        pass
    gc.collect()


def hash_password(password: str) -> str:
    """One-way hash for verifying master password (stored, not the password itself)."""
    salt = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return base64.b64encode(salt + h).decode()


def verify_password(password: str, stored: str) -> bool:
    try:
        raw = base64.b64decode(stored.encode())
        salt, h = raw[:16], raw[16:]
        h2 = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
        return h == h2
    except Exception:
        return False
