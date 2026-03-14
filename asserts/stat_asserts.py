from typing import Any, Dict

from asserts.response_asserts import ResponseAsserts


class StatsAsserts:
    @staticmethod
    def assert_stats(response) -> Dict[str, Any]:

        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)

        required = [
            "total_users",
            "total_posts",
            "total_comments",
            "most_common_reaction",
            "most_active_procrastinator",
            "average_comments_per_post",
        ]
        ResponseAsserts.assert_json_has_keys(data, required)

        assert isinstance(data["total_users"], int) and data["total_users"] >= 0
        assert isinstance(data["total_posts"], int) and data["total_posts"] >= 0
        assert isinstance(data["total_comments"], int) and data["total_comments"] >= 0
        assert isinstance(data["most_common_reaction"], str)
        assert isinstance(data["most_active_procrastinator"], str)
        assert isinstance(data["average_comments_per_post"], (int, float))

        return data