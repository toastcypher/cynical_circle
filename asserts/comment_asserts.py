from typing import Any, Dict, List
from asserts.response_asserts import ResponseAsserts

class CommentAsserts:
    @staticmethod
    def assert_comment_structure(comment: Dict[str, Any]) -> None:
        assert isinstance(comment, dict), f"Comment must be dict, got {type(comment)}: {comment}"

        required = ["id", "content", "post_id", "owner_id", "created_at"]
        ResponseAsserts.assert_json_has_keys(comment, required)

        assert isinstance(comment["id"], str) and comment["id"]
        assert isinstance(comment["content"], str) and comment["content"]
        assert isinstance(comment["post_id"], str) and comment["post_id"]
        assert isinstance(comment["owner_id"], str) and comment["owner_id"]
        assert isinstance(comment["created_at"], str) and comment["created_at"]

    @staticmethod
    def assert_comment_created(response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 201)
        data = ResponseAsserts.safe_json(response)
        CommentAsserts.assert_comment_structure(data)
        return data

    @staticmethod
    def assert_comments_list(response) -> List[Dict[str, Any]]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)
        assert isinstance(data, list), f"Expected list of comments, got {type(data)}: {data}"
        for idx, comment in enumerate(data):
            try:
                CommentAsserts.assert_comment_structure(comment)
            except AssertionError as e:
                raise AssertionError(f"Invalid comment at index {idx}: {e}")
        return data

    @staticmethod
    def assert_comment_deleted(response) -> None:
        ResponseAsserts.assert_status(response, 204)