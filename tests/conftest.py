import os

import pytest

from asserts import AuthAsserts, UserAsserts
from config import BASE_URL
from clients import BaseApiClient, CynicalCircleClient
from data import valid_user_payload, valid_post_payload, valid_comment_payload


@pytest.fixture
def base_api() -> BaseApiClient:
    return BaseApiClient(BASE_URL)


@pytest.fixture
def cc_api(base_api: BaseApiClient) -> CynicalCircleClient:
    return CynicalCircleClient(base_api)


@pytest.fixture
def registered_user_credentials(cc_api: CynicalCircleClient):
    env_email = os.getenv("AUTH_EMAIL")
    env_password = os.getenv("AUTH_PASSWORD")
    if env_email and env_password:
        yield {
            "email": env_email,
            "password": env_password,
        }
        return

    payload = valid_user_payload()
    response = cc_api.create_user(
        username=payload["username"],
        email=payload["email"],
        password=payload["password"],
    )
    created_user = UserAsserts.assert_user_created(response)
    user_id = created_user["id"]

    yield {
        "email": payload["email"],
        "password": payload["password"],
    }

    cleanup_base_api = BaseApiClient(BASE_URL)
    cleanup_cc_api = CynicalCircleClient(cleanup_base_api)
    login_response = cleanup_cc_api.login_with_payload(
        {
            "email": payload["email"],
            "password": payload["password"],
        }
    )
    login_data = AuthAsserts.assert_login_success(login_response)
    cleanup_base_api.set_token(login_data["access_token"])
    cleanup_cc_api.delete_user(user_id)


@pytest.fixture
def auth_cc_api(
    registered_user_credentials,
) -> CynicalCircleClient:
    auth_base_api = BaseApiClient(BASE_URL)
    auth_cc_api = CynicalCircleClient(auth_base_api)

    response = auth_cc_api.login_with_payload(registered_user_credentials)
    data = AuthAsserts.assert_login_success(response)
    auth_base_api.set_token(data["access_token"])
    return auth_cc_api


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
