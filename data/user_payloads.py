from typing import Any, Dict

from .utils import random_email, random_string


def valid_user_payload() -> Dict[str, Any]:
    return {
        "username": random_string(),
        "email": random_email(),
        "password": "P@ssw0rd!",
    }


def user_payload_missing_field(field_name: str) -> Dict[str, Any]:
    payload = valid_user_payload()
    payload.pop(field_name, None)
    return payload


def eq_email_values() -> Dict[str, Any]:
    return {
        "valid_normal": "user@example.com",
        "valid_caps": "USER@EXAMPLE.COM",
        "invalid_no_at": "userexample.com",
        "invalid_no_domain": "user@",
        "invalid_empty": "",
        "invalid_none": None,
    }


def user_status_values() -> Dict[str, str]:
    return {
        "valid": "running_on_caffeine",
        "invalid": "definitely_not_a_real_status",
    }
