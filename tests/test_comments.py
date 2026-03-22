import uuid

import pytest

from asserts import AuthAsserts, CommentAsserts, ResponseAsserts, UserAsserts
from clients import BaseApiClient, CynicalCircleClient
from config import BASE_URL
from data import (
    comment_payload_missing_field,
    valid_comment_payload,
    valid_user_payload,
)


@pytest.mark.comments
def test_tc_c01_success_create_comment(auth_cc_api, post_factory):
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


@pytest.mark.comments
def test_tc_c02_create_comment_without_token(cc_api, post_factory):
    post_id, _ = post_factory()
    payload = valid_comment_payload(post_id=post_id)

    response = cc_api.create_comment(post_id=post_id, content=payload["content"])
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.comments
def test_tc_c03_create_comment_without_text(auth_cc_api, post_factory):
    post_id, _ = post_factory()
    payload = comment_payload_missing_field("content", post_id=post_id)

    response = auth_cc_api.create_comment_with_payload(post_id, payload)
    ResponseAsserts.assert_status(response, 422)


@pytest.mark.comments
def test_tc_c04_get_comments_list(auth_cc_api, comment_factory):
    post_id, _, _ = comment_factory()

    response = auth_cc_api.get_comments_for_post(post_id)
    CommentAsserts.assert_comments_list(response)


@pytest.mark.comments
def test_tc_c05_comments_pagination(auth_cc_api, post_factory, comment_factory):
    post_id, _ = post_factory()
    for _ in range(3):
        comment_factory(post_id=post_id)

    full_response = auth_cc_api.get_comments_for_post(post_id, skip=0, limit=100)
    full_comments = CommentAsserts.assert_comments_list(full_response)

    paged_response = auth_cc_api.get_comments_for_post(post_id, skip=1, limit=2)
    paged_comments = CommentAsserts.assert_comments_list(paged_response)

    expected_ids = [comment["id"] for comment in full_comments[1:3]]
    actual_ids = [comment["id"] for comment in paged_comments]
    assert actual_ids == expected_ids, (
        f"Unexpected pagination slice. Expected ids {expected_ids!r}, got {actual_ids!r}"
    )


@pytest.mark.comments
def test_tc_c07_success_delete_comment(auth_cc_api, comment_factory):
    post_id, comment_id, _ = comment_factory()

    response = auth_cc_api.delete_comment(post_id, comment_id)
    CommentAsserts.assert_comment_deleted(response)


@pytest.mark.comments
def test_tc_c08_delete_comment_without_token(cc_api, comment_factory):
    post_id, comment_id, _ = comment_factory()

    response = cc_api.delete_comment(post_id, comment_id)
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.comments
def test_tc_c09_delete_foreign_comment(auth_cc_api, post_factory):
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

    post_id, _ = post_factory()
    comment_payload = valid_comment_payload(post_id=post_id)
    create_comment_response = auth_cc_api.create_comment(
        post_id=post_id,
        content=comment_payload["content"],
    )
    created_comment = CommentAsserts.assert_comment_created(create_comment_response)
    comment_id = created_comment["id"]

    try:
        response = foreign_cc_api.delete_comment(post_id, comment_id)
        ResponseAsserts.assert_status_in(response, [403, 404])
    finally:
        auth_cc_api.delete_comment(post_id, comment_id)
        if foreign_user_id:
            auth_cc_api.delete_user(foreign_user_id)
