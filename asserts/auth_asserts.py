from typing import Any, Dict
import requests
from asserts.response_asserts import ResponseAsserts


class AuthAsserts:
    @staticmethod
    def assert_login_success(response: requests.Response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)

        ResponseAsserts.assert_json_has_keys(
            data,
            ["access_token", "expires_in"],
        )

        token = data.get("access_token")
        token_type = data.get("token_type", "bearer")
        expires_in = data.get("expires_in")

        assert isinstance(token, str) and token, (
            f"access_token must be non-empty str. Got: {type(token)} value={token!r}"
        )
        assert token_type == "bearer", (
            f"token_type must be 'bearer'. Got: {token_type!r}"
        )
        assert isinstance(expires_in, int) and expires_in > 0, (
            f"expires_in must be positive int. Got: {expires_in!r}"
        )

        return data

    @staticmethod
    def assert_login_validation_error(response: requests.Response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 422)
        data = ResponseAsserts.safe_json(response)
        ResponseAsserts.assert_json_has_keys(data, ["detail"])
        detail = data.get("detail")
        assert isinstance(detail, list), (
            f"'detail' must be list. Got: {type(detail)} value={detail!r}"
        )
        return data

    @staticmethod
    def assert_unauthorized(response: requests.Response) -> None:
        ResponseAsserts.assert_status_in(response, [401, 403])