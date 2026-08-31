"""Short-code generation helpers."""
import secrets
import string

ALPHABET = string.ascii_letters + string.digits
DEFAULT_LENGTH = 6


def generate_short_code(length: int = DEFAULT_LENGTH) -> str:
    """Generate a random URL-safe short code."""
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
