import asyncio
import base64
import hashlib
import hmac
import secrets

from cryptography.fernet import Fernet
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

_hasher = PasswordHash.recommended()  # Argon2id
# Verified when an account does not exist, so both cases take similar time.
DUMMY_PASSWORD_HASH = _hasher.hash(secrets.token_urlsafe(32))


async def hash_password(password: str) -> str:
    return await asyncio.to_thread(_hasher.hash, password)


async def verify_password(password_hash: str, password: str) -> bool:
    try:
        return await asyncio.to_thread(_hasher.verify, password, password_hash)
    except UnknownHashError:
        return False


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """For high-entropy random tokens only."""
    return hashlib.sha256(token.encode()).hexdigest()


def keyed_hash(secret: str, *parts: str) -> str:
    """For low-entropy values such as 6-digit codes, which need a secret key."""
    return hmac.new(secret.encode(), "\x1f".join(parts).encode(), "sha256").hexdigest()


def new_numeric_code(length: int) -> str:
    return "".join(secrets.choice("0123456789") for _ in range(length))


def payload_cipher(secret: str) -> Fernet:
    """Encrypts data at rest that must be read back, such as queued emails."""
    key = hmac.new(secret.encode(), b"email-outbox-v1", "sha256").digest()
    return Fernet(base64.urlsafe_b64encode(key))
