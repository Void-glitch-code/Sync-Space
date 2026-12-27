from uuid import uuid4

import pytest
from jwt.exceptions import InvalidTokenError

from app.modules.auth.security import (
    create_access_token,
    decode_access_token,
)


def test_access_token_round_trip():
    user_id = uuid4()

    token = create_access_token(user_id)

    assert decode_access_token(token) == user_id


def test_invalid_token_is_rejected():
    with pytest.raises(InvalidTokenError):
        decode_access_token("invalid.token.value")


def test_refresh_type_token_is_rejected():
    import jwt

    from datetime import datetime, timedelta, timezone
    from app.core.config import settings

    payload = {
        "sub": str(uuid4()),
        "type": "refresh",
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    with pytest.raises(InvalidTokenError):
        decode_access_token(token)