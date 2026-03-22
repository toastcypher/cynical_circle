import pytest

from asserts import AuthAsserts, ResponseAsserts
from data import invalid_login_wrong_password, login_payload_missing_field


@pytest.mark.auth
def test_tc_a01_success_login(cc_api, registered_user_credentials):
    response = cc_api.login_with_payload(registered_user_credentials)
    AuthAsserts.assert_login_success(response)


@pytest.mark.auth
@pytest.mark.parametrize(
    "missing_field",
    [
        "email",
        "password",
    ],
)
def test_tc_a02_login_missing_required_field(cc_api, missing_field):
    payload = login_payload_missing_field(missing_field)
    response = cc_api.login_with_payload(payload)
    AuthAsserts.assert_login_validation_error(response)


@pytest.mark.auth
def test_tc_a04_login_with_invalid_credentials(cc_api, registered_user_credentials):
    payload = dict(registered_user_credentials)
    payload["password"] = invalid_login_wrong_password()["password"]
    response = cc_api.login_with_payload(payload)
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc_a06_success_logout(auth_cc_api):
    response = auth_cc_api.logout()
    ResponseAsserts.assert_status(response, 200)


@pytest.mark.auth
def test_tc_a07_logout_without_authorization(cc_api):
    response = cc_api.logout()
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc_a09_refresh_returns_new_access_token(auth_cc_api):
    response = auth_cc_api.refresh_token()
    data = AuthAsserts.assert_login_success(response)
    token = data.get("access_token")
    assert isinstance(token, str) and token


@pytest.mark.auth
def test_tc_a10_refresh_without_token(cc_api):
    response = cc_api.refresh_token()
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc_a11_refresh_with_invalid_token(cc_api):
    cc_api.api.set_token("invalid-token")
    response = cc_api.refresh_token()
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc_a13_get_current_user(auth_cc_api):
    response = auth_cc_api.get_me()
    ResponseAsserts.assert_status(response, 200)


@pytest.mark.auth
def test_tc_a14_get_me_without_token(cc_api):
    response = cc_api.get_me()
    AuthAsserts.assert_unauthorized(response)
