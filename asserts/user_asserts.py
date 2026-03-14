from typing import Any, Dict, List

from asserts.response_asserts import ResponseAsserts


class UserAsserts:
    @staticmethod
    def assert_user_structure(user: Dict[str, Any]) -> None:
        assert isinstance(user, dict), f"User must be dict, got {type(user)}: {user}"

        required_keys = ["id", "username", "email"]
        ResponseAsserts.assert_json_has_keys(user, required_keys)

        assert isinstance(user["id"], str) and user["id"], (
            f"id must be non-empty str. Got: {user['id']!r}"
        )
        assert isinstance(user["username"], str) and user["username"], (
            f"username must be non-empty str. Got: {user['username']!r}"
        )
        assert isinstance(user["email"], str) and user["email"], (
            f"email must be non-empty str. Got: {user['email']!r}"
        )

        is_active = user.get("is_active")
        if is_active is not None:
            assert isinstance(is_active, bool), (
                f"is_active must be bool or omitted. Got: {is_active!r}"
            )

        status = user.get("status")
        if status is not None:
            assert isinstance(status, str), (
                f"status must be str or null. Got: {status!r}"
            )

    @staticmethod
    def assert_user_created(response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 201)
        data = ResponseAsserts.safe_json(response)
        UserAsserts.assert_user_structure(data)
        return data

    @staticmethod
    def assert_user_fetched(response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)
        UserAsserts.assert_user_structure(data)
        return data

    @staticmethod
    def assert_users_list(response) -> List[Dict[str, Any]]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)

        assert isinstance(data, list), f"Expected list of users, got {type(data)}: {data}"
        for idx, user in enumerate(data):
            try:
                UserAsserts.assert_user_structure(user)
            except AssertionError as e:
                raise AssertionError(f"Invalid user at index {idx}: {e}")

        return data

    @staticmethod
    def assert_user_deleted(response) -> None:
        ResponseAsserts.assert_status(response, 204)

    @staticmethod
    def assert_user_status_updated(response, expected_status: str) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)
        UserAsserts.assert_user_structure(data)
        actual_status = data.get("status")
        assert actual_status == expected_status, (
            f"Unexpected status. Expected: {expected_status!r}, got: {actual_status!r}"
        )
        return data