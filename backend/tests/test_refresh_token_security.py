from app.modules.auth.security import (
    generate_refresh_token,
    hash_refresh_token,
)


def test_refresh_token_generation():
    token = generate_refresh_token()

    assert isinstance(token, str)
    assert len(token) > 50


def test_refresh_tokens_are_unique():
    token_one = generate_refresh_token()
    token_two = generate_refresh_token()

    assert token_one != token_two


def test_refresh_token_hashing():
    token = generate_refresh_token()

    hashed = hash_refresh_token(token)

    assert len(hashed) == 64
    assert hashed != token
    assert hash_refresh_token(token) == hashed