import pytest

from asserts import ResponseAsserts


@pytest.mark.root
def test_tc_r01_get_service_info_from_root_endpoint(cc_api):
    response = cc_api.root()
    ResponseAsserts.assert_status(response, 200)

    data = ResponseAsserts.safe_json(response)
    assert isinstance(data, dict), f"Expected dict response from root endpoint, got {type(data)}: {data!r}"
    assert data, f"Expected non-empty response body from root endpoint, got: {data!r}"
