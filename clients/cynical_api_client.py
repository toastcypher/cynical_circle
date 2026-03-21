from typing import Dict, Any, Optional
import uuid
import requests


class CynicalCircleClient:
    def __init__(self, api):
        self.api = api

    def _store_access_token_if_present(self, response: requests.Response) -> requests.Response:
        if response.ok:
            body = self._safe_json(response)
            token = body.get("access_token")
            if isinstance(token, str) and token:
                self.api.set_token(token)
        return response

    @staticmethod
    def _validate_uuid(value: str, field_name: str) -> None:
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be str (uuid)")
        try:
            uuid.UUID(value)
        except (ValueError, TypeError):
            raise ValueError(f"{field_name} must be valid UUID string")

    @staticmethod
    def _validate_positive_int(value: int, field_name: str) -> None:
        if not isinstance(value, int):
            raise TypeError(f"{field_name} must be int")
        if value < 0:
            raise ValueError(f"{field_name} must be >= 0")

    @staticmethod
    def _safe_json(response: requests.Response) -> Dict[str, Any]:
        try:
            data = response.json()
            if isinstance(data, dict):
                return data
            return {}
        except ValueError:
            return {}


    def root(self) -> requests.Response:
        return self.api.request("GET", "/")

    def get_stats(self) -> requests.Response:
        return self.api.request("GET", "/stats/")


    def login_with_payload(self, payload: Dict[str, Any]) -> requests.Response:
        if not isinstance(payload, dict):
            raise TypeError("payload must be dict")

        response = self.api.request("POST", "/auth/login", json=payload)
        return self._store_access_token_if_present(response)

    def login(self, email: str, password: str) -> requests.Response:
        if not isinstance(email, str):
            raise TypeError("email must be str")
        if not isinstance(password, str):
            raise TypeError("password must be str")

        payload: Dict[str, Any] = {"email": email, "password": password}
        return self.login_with_payload(payload)

    def logout(self) -> requests.Response:
        return self.api.request("POST", "/auth/logout")

    def get_me(self) -> requests.Response:
        return self.api.request("GET", "/auth/me")

    def refresh_token(self) -> requests.Response:
        response = self.api.request("POST", "/auth/refresh")
        return self._store_access_token_if_present(response)


    def create_user(self, username: str, email: str, password: str) -> requests.Response:
        if not isinstance(username, str):
            raise TypeError("username must be str")
        if not isinstance(email, str):
            raise TypeError("email must be str")
        if not isinstance(password, str):
            raise TypeError("password must be str")

        payload: Dict[str, Any] = {
            "username": username,
            "email": email,
            "password": password,
        }
        return self.create_user_with_payload(payload)

    def create_user_with_payload(self, payload: Dict[str, Any]) -> requests.Response:
        if not isinstance(payload, dict):
            raise TypeError("payload must be dict")
        return self.api.request("POST", "/users/", json=payload)

    def read_users(self, skip: int = 0, limit: int = 100) -> requests.Response:
        self._validate_positive_int(skip, "skip")
        self._validate_positive_int(limit, "limit")

        params: Dict[str, Any] = {"skip": skip, "limit": limit}
        return self.api.request("GET", "/users/", params=params)

    def read_user(self, user_id: str) -> requests.Response:
        self._validate_uuid(user_id, "user_id")
        return self.api.request("GET", f"/users/{user_id}")

    def delete_user(self, user_id: str) -> requests.Response:
        self._validate_uuid(user_id, "user_id")
        return self.api.request("DELETE", f"/users/{user_id}")

    def update_user_status(self, user_id: str, new_status: str) -> requests.Response:
        self._validate_uuid(user_id, "user_id")
        if not isinstance(new_status, str):
            raise TypeError("new_status must be str")

        params: Dict[str, Any] = {"new_status": new_status}
        return self.api.request("PUT", f"/users/{user_id}/status", params=params)


    def create_post(
            self,
            title: str,
            content: str,
            owner_id: Optional[str] = None,
    ) -> requests.Response:
        if not isinstance(title, str):
            raise TypeError("title must be str")
        if not isinstance(content, str):
            raise TypeError("content must be str")
        if owner_id is not None:
            self._validate_uuid(owner_id, "owner_id")

        payload: Dict[str, Any] = {
            "title": title,
            "content": content,
        }
        if owner_id is not None:
            payload["owner_id"] = owner_id

        return self.create_post_with_payload(payload)

    def create_post_with_payload(self, payload: Dict[str, Any]) -> requests.Response:
        if not isinstance(payload, dict):
            raise TypeError("payload must be dict")
        return self.api.request("POST", "/posts/", json=payload)

    def read_posts(self, skip: int = 0, limit: int = 100) -> requests.Response:
        self._validate_positive_int(skip, "skip")
        self._validate_positive_int(limit, "limit")

        params: Dict[str, Any] = {"skip": skip, "limit": limit}
        return self.api.request("GET", "/posts/", params=params)

    def read_post(self, post_id: str) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        return self.api.request("GET", f"/posts/{post_id}")

    def delete_post(self, post_id: str) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        return self.api.request("DELETE", f"/posts/{post_id}")

    def react_to_post(self, post_id: str, reaction_type: str) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        if not isinstance(reaction_type, str):
            raise TypeError("reaction_type must be str")

        params: Dict[str, Any] = {"reaction_type": reaction_type}
        return self.api.request("POST", f"/posts/{post_id}/react", params=params)


    def create_comment(
            self,
            post_id: str,
            content: str,
            owner_id: Optional[str] = None,
    ) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        if not isinstance(content, str):
            raise TypeError("content must be str")
        if owner_id is not None:
            self._validate_uuid(owner_id, "owner_id")

        payload: Dict[str, Any] = {"content": content}
        if owner_id is not None:
            payload["owner_id"] = owner_id

        return self.create_comment_with_payload(post_id, payload)

    def create_comment_with_payload(
            self,
            post_id: str,
            payload: Dict[str, Any],
    ) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        if not isinstance(payload, dict):
            raise TypeError("payload must be dict")
        return self.api.request("POST", f"/posts/{post_id}/comments/", json=payload)

    def get_comments_for_post(
            self,
            post_id: str,
            skip: int = 0,
            limit: int = 100,
    ) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        self._validate_positive_int(skip, "skip")
        self._validate_positive_int(limit, "limit")

        params: Dict[str, Any] = {"skip": skip, "limit": limit}
        return self.api.request("GET", f"/posts/{post_id}/comments/", params=params)

    def delete_comment(self, post_id: str, comment_id: str) -> requests.Response:
        self._validate_uuid(post_id, "post_id")
        self._validate_uuid(comment_id, "comment_id")
        return self.api.request(
            "DELETE",
            f"/posts/{post_id}/comments/{comment_id}",
        )
