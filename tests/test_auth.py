import pytest

from asserts.auth_asserts import AuthAsserts
from asserts.response_asserts import ResponseAsserts
from asserts.user_asserts import UserAsserts
from data import invalid_login_wrong_password, valid_login_credentials


@pytest.mark.auth
def test_tc001_success_login(cc_api):
    creds = valid_login_credentials()
    response = cc_api.login(creds["email"], creds["password"])
    AuthAsserts.assert_login_success(response)


@pytest.mark.auth
@pytest.mark.parametrize(
    "payload",
    [
        {"password": "P@ssw0rd!"},  # нет email
        {"email": "user@example.com"},  # нет password
    ],
)
def test_tc002_login_missing_required_field(base_api, payload):
    response = base_api.request("POST", "/auth/login", json=payload)
    AuthAsserts.assert_login_validation_error(response)


@pytest.mark.auth
def test_tc004_login_with_invalid_credentials(cc_api):
    creds = invalid_login_wrong_password()
    response = cc_api.login(creds["email"], creds["password"])
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc006_success_logout(auth_cc_api):
    response = auth_cc_api.logout()
    ResponseAsserts.assert_status(response, 200)


@pytest.mark.auth
def test_tc007_logout_without_authorization(cc_api):
    response = cc_api.logout()
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc008_double_logout(auth_cc_api):
    first = auth_cc_api.logout()
    ResponseAsserts.assert_status(first, 200)
    second = auth_cc_api.logout()
    ResponseAsserts.assert_status_in(second, [200, 401, 403])


@pytest.mark.auth
def test_tc009_refresh_returns_new_access_token(auth_cc_api):
    response = auth_cc_api.refresh_token()
    data = AuthAsserts.assert_login_success(response)
    token = data.get("access_token")
    assert isinstance(token, str) and token


@pytest.mark.auth
def test_tc010_refresh_without_token(cc_api):
    response = cc_api.refresh_token()
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc011_refresh_with_invalid_token(base_api, cc_api):
    base_api.set_token("invalid-token")
    response = cc_api.refresh_token()
    AuthAsserts.assert_unauthorized(response)


@pytest.mark.auth
def test_tc013_get_current_user(auth_cc_api):
    response = auth_cc_api.get_me()
    ResponseAsserts.assert_status(response, 200)


@pytest.mark.auth
def test_tc014_get_me_without_token(cc_api):
    response = cc_api.get_me()
    AuthAsserts.assert_unauthorized(response)

