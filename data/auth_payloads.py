import os
from typing import Dict

DEFAULT_LOGIN_EMAIL = "user@example.com"
DEFAULT_LOGIN_PASSWORD = "P@ssw0rd!"


def valid_login_credentials() -> Dict[str, str]:
    email = os.getenv("AUTH_EMAIL")
    password = os.getenv("AUTH_PASSWORD")

    if not email or not password:
        raise ValueError("AUTH_EMAIL or AUTH_PASSWORD not set in environment")

    return {
        "email": email,
        "password": password,
    }


def invalid_login_wrong_password() -> Dict[str, str]:
    return {
        "email": os.getenv("AUTH_EMAIL", DEFAULT_LOGIN_EMAIL),
        "password": "definitely-wrong-password",
    }


def invalid_login_empty_password() -> Dict[str, str]:
    return {
        "email": os.getenv("AUTH_EMAIL", DEFAULT_LOGIN_EMAIL),
        "password": "",
    }


def login_payload_missing_field(field_name: str) -> Dict[str, str]:
    if field_name not in {"email", "password"}:
        raise ValueError("field_name must be 'email' or 'password'")

    payload = {
        "email": DEFAULT_LOGIN_EMAIL,
        "password": DEFAULT_LOGIN_PASSWORD,
    }
    payload.pop(field_name)
    return payload
