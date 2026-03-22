import uuid

import pytest

from asserts import (
    AuthAsserts,
    CommentAsserts,
    PostAsserts,
    ResponseAsserts,
    UserAsserts,
)
from clients import BaseApiClient, CynicalCircleClient
from config import BASE_URL
from data import (
    post_payload_missing_field,
    post_reaction_values,
    valid_comment_payload,
    valid_post_payload,
    valid_user_payload,
)


@pytest.mark.posts
def test_tc_p01_success_create_post(auth_cc_api):
    payload = valid_post_payload()
    response = auth_cc_api.create_post(**payload)
    data = PostAsserts.assert_post_created(response)

    try:
        assert data["title"] == payload["title"]
        assert data["content"] == payload["content"]
    finally:
        post_id = data.get("id")
        if post_id:
            auth_cc_api.delete_post(post_id)


@pytest.mark.posts
def test_tc_p02_create_post_without_authorization(cc_api):
    payload = valid_post_payload()
    response = cc_api.create_post(**payload)
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.posts
def test_tc_p03_create_post_without_required_field(auth_cc_api):
    payload = post_payload_missing_field("title")
    response = auth_cc_api.create_post_with_payload(payload)
    ResponseAsserts.assert_status(response, 422)


@pytest.mark.posts
def test_tc_p06_get_posts_list(auth_cc_api, post_factory):
    post_factory()
    response = auth_cc_api.read_posts()
    PostAsserts.assert_posts_list(response)


@pytest.mark.posts
def test_tc_p07_posts_pagination(auth_cc_api, post_factory):
    for _ in range(3):
        post_factory()

    full_response = auth_cc_api.read_posts(skip=0, limit=100)
    full_posts = PostAsserts.assert_posts_list(full_response)

    paged_response = auth_cc_api.read_posts(skip=1, limit=2)
    paged_posts = PostAsserts.assert_posts_list(paged_response)

    expected_ids = [post["id"] for post in full_posts[1:3]]
    actual_ids = [post["id"] for post in paged_posts]
    assert actual_ids == expected_ids, (
        f"Unexpected pagination slice. Expected ids {expected_ids!r}, got {actual_ids!r}"
    )


@pytest.mark.posts
def test_tc_p10_get_post_by_valid_id(auth_cc_api, post_factory):
    post_id, payload = post_factory()

    response = auth_cc_api.read_post(post_id)
    data = PostAsserts.assert_post_fetched(response)

    assert data["id"] == post_id
    assert data["title"] == payload["title"]
    assert data["content"] == payload["content"]


@pytest.mark.posts
def test_tc_p12_get_nonexistent_post(auth_cc_api):
    nonexistent_post_id = str(uuid.uuid4())

    response = auth_cc_api.read_post(nonexistent_post_id)
    ResponseAsserts.assert_status_in(response, [404, 400])


@pytest.mark.posts
def test_tc_p14_success_delete_post(auth_cc_api, post_factory):
    post_id, _ = post_factory()

    response = auth_cc_api.delete_post(post_id)
    PostAsserts.assert_post_deleted(response)


@pytest.mark.posts
def test_tc_p15_delete_post_without_authorization(cc_api, post_factory):
    post_id, _ = post_factory()

    response = cc_api.delete_post(post_id)
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.posts
def test_tc_p16_delete_foreign_post(auth_cc_api):
    user_payload = valid_user_payload()
    create_user_response = auth_cc_api.create_user(**user_payload)
    created_user = UserAsserts.assert_user_created(create_user_response)
    foreign_user_id = created_user.get("id")

    foreign_base_api = BaseApiClient(BASE_URL)
    foreign_cc_api = CynicalCircleClient(foreign_base_api)
    AuthAsserts.assert_login_success(
        foreign_cc_api.login_with_payload(
        {
            "email": user_payload["email"],
            "password": user_payload["password"],
        }
    )
    )

    post_response = auth_cc_api.create_post(**valid_post_payload())
    post_data = PostAsserts.assert_post_created(post_response)
    post_id = post_data["id"]

    try:
        response = foreign_cc_api.delete_post(post_id)
        ResponseAsserts.assert_status_in(response, [403, 404])
    finally:
        auth_cc_api.delete_post(post_id)
        if foreign_user_id:
            auth_cc_api.delete_user(foreign_user_id)


@pytest.mark.posts
def test_tc_p20_success_react_to_post(auth_cc_api, post_factory):
    post_id, _ = post_factory()
    reaction = post_reaction_values()

    response = auth_cc_api.react_to_post(post_id, reaction["valid"])
    PostAsserts.assert_reaction_applied(response, reaction["valid"])


@pytest.mark.posts
def test_tc_p21_react_to_post_without_authorization(cc_api, post_factory):
    post_id, _ = post_factory()
    reaction = post_reaction_values()

    response = cc_api.react_to_post(post_id, reaction["valid"])
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.posts
def test_tc_p25_success_create_comment(auth_cc_api, post_factory):
    post_id, _ = post_factory()
    payload = valid_comment_payload(post_id=post_id)

    response = auth_cc_api.create_comment(post_id=post_id, content=payload["content"])
    data = CommentAsserts.assert_comment_created(response)

    try:
        assert data["post_id"] == post_id
        assert data["content"] == payload["content"]
    finally:
        comment_id = data.get("id")
        if comment_id:
            auth_cc_api.delete_comment(post_id, comment_id)


@pytest.mark.posts
def test_tc_p26_create_comment_without_authorization(cc_api, post_factory):
    post_id, _ = post_factory()
    payload = valid_comment_payload(post_id=post_id)

    response = cc_api.create_comment(post_id=post_id, content=payload["content"])
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.posts
def test_tc_p29_get_post_comments(auth_cc_api, comment_factory):
    post_id, _, _ = comment_factory()

    response = auth_cc_api.get_comments_for_post(post_id)
    CommentAsserts.assert_comments_list(response)


@pytest.mark.posts
def test_tc_p33_success_delete_comment(auth_cc_api, comment_factory):
    post_id, comment_id, _ = comment_factory()

    response = auth_cc_api.delete_comment(post_id, comment_id)
    CommentAsserts.assert_comment_deleted(response)
