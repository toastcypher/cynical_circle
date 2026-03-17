import pytest

from config import BASE_URL
from clients.base_api_client import BaseApiClient
from clients.cynical_api_client import CynicalCircleClient
from data import (
    valid_login_credentials,
    valid_user_payload,
    valid_post_payload,
    valid_comment_payload,
)


@pytest.fixture
def base_api() -> BaseApiClient:
    return BaseApiClient(BASE_URL)


@pytest.fixture
def cc_api(base_api: BaseApiClient) -> CynicalCircleClient:
    return CynicalCircleClient(base_api)


@pytest.fixture
def auth_cc_api(base_api: BaseApiClient, cc_api: CynicalCircleClient) -> CynicalCircleClient:
    creds = valid_login_credentials()
    response = cc_api.login(creds["email"], creds["password"])
    data = response.json()
    token = data.get("access_token")
    if not isinstance(token, str) or not token:
        raise RuntimeError(f"Failed to obtain access token from login response: {data!r}")
    base_api.set_token(token)
    return cc_api


@pytest.fixture
def user_factory(auth_cc_api: CynicalCircleClient):
    created_ids = []

    def _create(payload=None):
        if payload is None:
            payload = valid_user_payload()
        response = auth_cc_api.create_user(
            username=payload["username"],
            email=payload["email"],
            password=payload["password"],
        )
        data = response.json()
        user_id = data.get("id")
        created_ids.append(user_id)
        return user_id, payload

    yield _create

    for user_id in created_ids:
        if user_id:
            auth_cc_api.delete_user(user_id)


@pytest.fixture
def post_factory(auth_cc_api: CynicalCircleClient):
    created_ids = []

    def _create(owner_id=None, payload=None):
        if payload is None:
            payload = valid_post_payload(owner_id=owner_id)
        response = auth_cc_api.create_post(
            title=payload["title"],
            content=payload["content"],
            owner_id=payload.get("owner_id"),
        )
        data = response.json()
        post_id = data.get("id")
        created_ids.append(post_id)
        return post_id, payload

    yield _create

    for post_id in created_ids:
        if post_id:
            auth_cc_api.delete_post(post_id)


@pytest.fixture
def comment_factory(auth_cc_api: CynicalCircleClient, post_factory):
    created = []

    def _create(post_id=None, owner_id=None, payload=None):
        if post_id is None:
            post_id, _ = post_factory(owner_id=owner_id)
        if payload is None:
            payload = valid_comment_payload(post_id=post_id, owner_id=owner_id)

        response = auth_cc_api.create_comment(
            post_id=post_id,
            content=payload["content"],
            owner_id=payload.get("owner_id"),
        )
        data = response.json()
        comment_id = data.get("id")
        created.append((post_id, comment_id))
        return post_id, comment_id, payload

    yield _create

    for post_id, comment_id in created:
        if post_id and comment_id:
            auth_cc_api.delete_comment(post_id, comment_id)

