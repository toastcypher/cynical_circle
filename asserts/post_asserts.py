from typing import Any, Dict, List

from asserts.response_asserts import ResponseAsserts


class PostAsserts:
    @staticmethod
    def assert_reaction_structure(reaction: Dict[str, Any]) -> None:
        assert isinstance(reaction, dict), f"Reaction must be dict, got {type(reaction)}: {reaction}"

        required_keys = ["user_id", "type"]
        ResponseAsserts.assert_json_has_keys(reaction, required_keys)

        user_id = reaction["user_id"]
        r_type = reaction["type"]

        assert isinstance(user_id, str) and user_id, (
            f"user_id must be non-empty str. Got: {user_id!r}"
        )
        assert isinstance(r_type, str) and r_type in {"sigh", "facepalm", "cringe", "seen"}, (
            f"Invalid reaction type: {r_type!r}"
        )

    @staticmethod
    def assert_post_structure(post: Dict[str, Any]) -> None:
        assert isinstance(post, dict), f"Post must be dict, got {type(post)}: {post}"

        required_keys = ["id", "title", "content", "owner_id", "created_at"]
        ResponseAsserts.assert_json_has_keys(post, required_keys)

        assert isinstance(post["id"], str) and post["id"], (
            f"id must be non-empty str. Got: {post['id']!r}"
        )
        assert isinstance(post["title"], str) and post["title"], (
            f"title must be non-empty str. Got: {post['title']!r}"
        )
        assert isinstance(post["content"], str) and post["content"], (
            f"content must be non-empty str. Got: {post['content']!r}"
        )
        assert isinstance(post["owner_id"], str) and post["owner_id"], (
            f"owner_id must be non-empty str. Got: {post['owner_id']!r}"
        )
        assert isinstance(post["created_at"], str) and post["created_at"], (
            f"created_at must be non-empty str (ISO datetime). Got: {post['created_at']!r}"
        )

        reactions = post.get("reactions", [])
        assert isinstance(reactions, list), (
            f"reactions must be list, got {type(reactions)}: {reactions!r}"
        )
        for idx, reaction in enumerate(reactions):
            try:
                PostAsserts.assert_reaction_structure(reaction)
            except AssertionError as e:
                raise AssertionError(f"Invalid reaction at index {idx}: {e}")

    @staticmethod
    def assert_post_created(response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 201)
        data = ResponseAsserts.safe_json(response)
        PostAsserts.assert_post_structure(data)
        return data

    @staticmethod
    def assert_post_fetched(response) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)
        PostAsserts.assert_post_structure(data)
        return data

    @staticmethod
    def assert_posts_list(response) -> List[Dict[str, Any]]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)

        assert isinstance(data, list), f"Expected list of posts, got {type(data)}: {data}"
        for idx, post in enumerate(data):
            try:
                PostAsserts.assert_post_structure(post)
            except AssertionError as e:
                raise AssertionError(f"Invalid post at index {idx}: {e}")

        return data

    @staticmethod
    def assert_post_deleted(response) -> None:
        ResponseAsserts.assert_status(response, 204)

    @staticmethod
    def assert_reaction_applied(response, expected_reaction_type: str) -> Dict[str, Any]:
        ResponseAsserts.assert_status(response, 200)
        data = ResponseAsserts.safe_json(response)
        PostAsserts.assert_post_structure(data)

        reactions = data.get("reactions", [])
        types = [r.get("type") for r in reactions if isinstance(r, dict)]
        assert expected_reaction_type in types, (
            f"Expected reaction '{expected_reaction_type}' not found in reactions: {types}"
        )

        return data