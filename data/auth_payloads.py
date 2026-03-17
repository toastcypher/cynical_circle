import os
from typing import Dict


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
    creds = valid_login_credentials()
    creds["password"] = creds["password"] + "_wrong"
    return creds


def invalid_login_empty_password() -> Dict[str, str]:
    creds = valid_login_credentials()
    creds["password"] = ""
    return creds

