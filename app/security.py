"""
Password hashing helpers for app_user.password_hash.

Uses the `bcrypt` library directly (not passlib -- passlib's bcrypt
wrapper has a known incompatibility with bcrypt>=4.1's API and raises
"password cannot be longer than 72 bytes" even for short passwords).
"""
import bcrypt


def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False
