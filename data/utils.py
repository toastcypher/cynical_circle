import random
import string


def random_string(length: int = 8) -> str:
    return "".join(random.choices(string.ascii_letters, k=length))


def random_email() -> str:
    return f"{random_string(6).lower()}@example.com"

