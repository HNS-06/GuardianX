import hashlib
import hmac
import base64
import os
import secrets
import json
from datetime import datetime
from typing import Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def generate_device_id():
    prefix = secrets.token_hex(4).upper()
    suffix = secrets.token_hex(6).upper()
    return f"GX-{prefix}-{suffix}"


def generate_recovery_token():
    raw = secrets.token_urlsafe(32)
    return base64.b32encode(raw.encode()).decode().rstrip("=")


def generate_api_key():
    raw = secrets.token_hex(32)
    return f"gxsk_{raw}"


def generate_public_key():
    return f"gxpub_{secrets.token_hex(16)}"


def hash_data(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def hash_chain(previous_hash: str, data: str) -> str:
    combined = f"{previous_hash}:{data}:{datetime.now().isoformat()}"
    return hashlib.sha256(combined.encode()).hexdigest()


def encrypt_data(plaintext: str, key: bytes = None) -> tuple:
    if key is None:
        key = Fernet.generate_key()
    f = Fernet(key)
    encrypted = f.encrypt(plaintext.encode())
    return encrypted.decode(), key.decode()


def decrypt_data(encrypted: str, key: str) -> str:
    f = Fernet(key.encode())
    decrypted = f.decrypt(encrypted.encode())
    return decrypted.decode()


def derive_key(password: str, salt: bytes = None) -> tuple:
    if salt is None:
        salt = os.urandom(16)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt


def sign_data(data: str, secret: str) -> str:
    return hmac.new(secret.encode(), data.encode(), hashlib.sha256).hexdigest()


def verify_signature(data: str, signature: str, secret: str) -> bool:
    expected = sign_data(data, secret)
    return hmac.compare_digest(expected, signature)


def mask_sensitive(value: str, show_chars: int = 4) -> str:
    if len(value) <= show_chars:
        return "*" * len(value)
    return value[:show_chars] + "*" * (len(value) - show_chars)


def generate_evidence_hash(event_data: dict, prev_hash: str = "") -> str:
    payload = json.dumps(event_data, sort_keys=True)
    combined = f"{prev_hash}:{payload}"
    return hashlib.sha256(combined.encode()).hexdigest()