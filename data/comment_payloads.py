from typing import Any, Dict, Optional

from .utils import random_string


def valid_comment_payload(post_id: str, owner_id: Optional[str] = None) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "content": random_string(24),
    }
    if owner_id is not None:
        payload["owner_id"] = owner_id
    return payload


def comment_payload_missing_field(
    field_name: str,
    post_id: str,
    owner_id: Optional[str] = None,
) -> Dict[str, Any]:
    payload = valid_comment_payload(post_id=post_id, owner_id=owner_id)
    payload.pop(field_name, None)
    return payload


def eq_comment_content_values() -> Dict[str, Any]:
    return {
        "valid_normal": "Nice post!",
        "valid_min_len": "A",
        "valid_long": "C" * 500,
        "invalid_empty": "",
        "invalid_none": None,
    }

