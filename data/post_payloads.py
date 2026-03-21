from typing import Any, Dict, Optional

from .utils import random_string


def valid_post_payload(owner_id: Optional[str] = None) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "title": random_string(),
        "content": random_string(32),
    }
    if owner_id is not None:
        payload["owner_id"] = owner_id
    return payload


def post_payload_missing_field(field_name: str, owner_id: Optional[str] = None) -> Dict[str, Any]:
    payload = valid_post_payload(owner_id=owner_id)
    payload.pop(field_name, None)
    return payload


def eq_post_title_values() -> Dict[str, Any]:
    return {
        "valid_normal": "Some title",
        "valid_min_len": "A",
        "valid_long": "T" * 255,
        "invalid_empty": "",
        "invalid_none": None,
    }


def eq_post_content_values() -> Dict[str, Any]:
    return {
        "valid_normal": "Some meaningful content",
        "valid_long": "C" * 1000,
        "invalid_empty": "",
        "invalid_none": None,
    }


def post_reaction_values() -> Dict[str, str]:
    return {
        "valid": "cringe",
        "invalid": "definitely_not_a_real_reaction",
    }
