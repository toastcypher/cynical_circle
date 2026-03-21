import uuid

import pytest

from asserts import ResponseAsserts, UserAsserts
from data import user_payload_missing_field, user_status_values, valid_user_payload


@pytest.mark.users
def test_tc_u01_success_create_user(auth_cc_api):
    payload = valid_user_payload()
    response = auth_cc_api.create_user(**payload)
    data = UserAsserts.assert_user_created(response)

    try:
        assert data["username"] == payload["username"]
        assert data["email"] == payload["email"]
    finally:
        user_id = data.get("id")
        if user_id:
            auth_cc_api.delete_user(user_id)


@pytest.mark.users
def test_tc_u02_create_user_without_email(auth_cc_api):
    payload = user_payload_missing_field("email")
    response = auth_cc_api.create_user_with_payload(payload)
    ResponseAsserts.assert_status(response, 422)


@pytest.mark.users
def test_tc_u05_create_user_with_duplicate_email(auth_cc_api, user_factory):
    _, existing_payload = user_factory()

    duplicate_payload = valid_user_payload()
    duplicate_payload["email"] = existing_payload["email"]

    response = auth_cc_api.create_user(**duplicate_payload)
    ResponseAsserts.assert_status_in(response, [400, 409, 422])


@pytest.mark.users
def test_tc_u07_get_users_list(auth_cc_api, user_factory):
    user_factory()
    response = auth_cc_api.read_users()
    UserAsserts.assert_users_list(response)


@pytest.mark.users
def test_tc_u08_users_pagination(auth_cc_api, user_factory):
    for _ in range(3):
        user_factory()

    full_response = auth_cc_api.read_users(skip=0, limit=100)
    full_users = UserAsserts.assert_users_list(full_response)

    paged_response = auth_cc_api.read_users(skip=1, limit=2)
    paged_users = UserAsserts.assert_users_list(paged_response)

    assert paged_users == full_users[1:3], (
        f"Unexpected pagination slice. Expected {full_users[1:3]!r}, got {paged_users!r}"
    )


@pytest.mark.users
def test_tc_u11_get_user_by_valid_id(auth_cc_api, user_factory):
    user_id, payload = user_factory()

    response = auth_cc_api.read_user(user_id)
    data = UserAsserts.assert_user_fetched(response)

    assert data["id"] == user_id
    assert data["username"] == payload["username"]
    assert data["email"] == payload["email"]


@pytest.mark.users
def test_tc_u13_get_nonexistent_user(auth_cc_api):
    nonexistent_user_id = str(uuid.uuid4())

    response = auth_cc_api.read_user(nonexistent_user_id)
    ResponseAsserts.assert_status_in(response, [404, 400])


@pytest.mark.users
def test_tc_u15_success_delete_user(auth_cc_api, user_factory):
    user_id, _ = user_factory()

    response = auth_cc_api.delete_user(user_id)
    UserAsserts.assert_user_deleted(response)


@pytest.mark.users
def test_tc_u19_success_update_user_status(auth_cc_api, user_factory):
    user_id, _ = user_factory()
    statuses = user_status_values()

    response = auth_cc_api.update_user_status(user_id, statuses["valid"])
    UserAsserts.assert_user_status_updated(response, statuses["valid"])


@pytest.mark.users
def test_tc_u20_update_user_status_with_invalid_value(auth_cc_api, user_factory):
    user_id, _ = user_factory()
    statuses = user_status_values()

    response = auth_cc_api.update_user_status(user_id, statuses["invalid"])
    ResponseAsserts.assert_status(response, 422)


@pytest.mark.users
def test_tc_u21_update_status_for_nonexistent_user(auth_cc_api):
    nonexistent_user_id = str(uuid.uuid4())
    statuses = user_status_values()

    response = auth_cc_api.update_user_status(nonexistent_user_id, statuses["valid"])
    ResponseAsserts.assert_status_in(response, [404, 400])
