import pytest

from asserts import ResponseAsserts, StatsAsserts


@pytest.mark.stats
def test_tc_s01_success_get_stats(cc_api):
    response = cc_api.get_stats()
    ResponseAsserts.assert_status(response, 200)


@pytest.mark.stats
def test_tc_s02_stats_response_structure(cc_api):
    response = cc_api.get_stats()
    StatsAsserts.assert_stats(response)
