import uuid

from app.core.security import (
    TokenType,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_hash_password_and_verify_round_trip() -> None:
    hashed = hash_password("Demo1234!")
    assert hashed != "Demo1234!"
    assert verify_password("Demo1234!", hashed)
    assert not verify_password("wrong-password", hashed)


def test_access_token_round_trip() -> None:
    user_id = uuid.uuid4()
    token = create_access_token(user_id)
    assert decode_token(token, TokenType.ACCESS) == str(user_id)


def test_access_token_rejected_as_refresh_token() -> None:
    user_id = uuid.uuid4()
    token = create_access_token(user_id)
    assert decode_token(token, TokenType.REFRESH) is None


def test_refresh_token_round_trip() -> None:
    user_id = uuid.uuid4()
    token = create_refresh_token(user_id)
    assert decode_token(token, TokenType.REFRESH) == str(user_id)


def test_decode_garbage_token_returns_none() -> None:
    assert decode_token("not-a-real-token", TokenType.ACCESS) is None
