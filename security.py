"""security.py - administrator authentication and audit logging."""

import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime


ADMIN_FILE = "admin.json"
LOG_FILE = "audit.log"
ITERATIONS = 200_000


def validate_new_password(password):
    """Enforce a basic password policy before creating administrator access."""
    if len(password) < 10 or not any(character.isdigit() for character in password):
        raise ValueError("Password must be at least 10 characters long and contain a digit.")


def _hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, ITERATIONS
    ).hex()


def set_admin_password(password, filename=ADMIN_FILE):
    validate_new_password(password)
    salt = secrets.token_bytes(16)
    data = {
        "salt": salt.hex(),
        "hash": _hash_password(password, salt),
        "iterations": ITERATIONS,
    }
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def check_password(password, filename=ADMIN_FILE):
    """Return False if credentials are missing, malformed or incorrect."""
    if not os.path.exists(filename):
        return False
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
        salt = bytes.fromhex(data["salt"])
        expected = data["hash"]
        iterations = int(data.get("iterations", ITERATIONS))
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, iterations
        ).hex()
        return hmac.compare_digest(actual, expected)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
        return False


def log_event(message, filename=LOG_FILE, level="INFO"):
    """Append a timestamped event; never include passwords in event messages."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    safe_message = str(message).replace("\n", " ").replace("\r", " ")
    with open(filename, "a", encoding="utf-8") as file:
        file.write(f"{timestamp} | {level} | {safe_message}\n")
