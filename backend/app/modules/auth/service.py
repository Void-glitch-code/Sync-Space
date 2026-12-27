
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.auth.exceptions import (
    InvalidRefreshTokenError,
    RefreshTokenReuseError,
)
from app.modules.auth.models import RefreshToken
from app.modules.auth.security import (
    generate_refresh_token,
    hash_refresh_token,
)


from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.modules.users.models import User, Profile
from app.modules.auth.security import hash_password

async def issue_refresh_token(
    db: AsyncSession,
    user_id: UUID,
    family_id: UUID | None = None,
) -> str:
    """
    Create a new refresh token and persist its hash.

    The caller controls the transaction and must commit.
    """

    raw_token = generate_refresh_token()

    token_record = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(raw_token),
        family_id=family_id or uuid4(),
        expires_at=(
            datetime.now(timezone.utc)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        ),
    )

    db.add(token_record)
    await db.flush()

    return raw_token


async def rotate_refresh_token(
    db: AsyncSession,
    raw_token: str,
) -> tuple[UUID, str]:
    """
    Validate and rotate a refresh token.

    Returns:
        (user_id, replacement_raw_token)

    The caller must commit successful rotations.

    On reuse detection, this function commits the family
    revocation before raising RefreshTokenReuseError.
    """

    token_hash = hash_refresh_token(raw_token)

    result = await db.execute(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    current = result.scalar_one_or_none()

    now = datetime.now(timezone.utc)

    if current is None:
        raise InvalidRefreshTokenError(
            "Invalid refresh token"
        )

    # A previously revoked token being presented again
    # indicates possible token theft or replay.
    if current.revoked_at is not None:

        await db.execute(
            update(RefreshToken)
            .where(
                RefreshToken.family_id == current.family_id
            )
            .where(
                RefreshToken.revoked_at.is_(None)
            )
            .values(revoked_at=now)
        )

        # Persist the security action before raising.
        await db.commit()

        raise RefreshTokenReuseError(
            "Refresh token reuse detected"
        )

    if current.expires_at <= now:
        raise InvalidRefreshTokenError(
            "Refresh token expired"
        )

    # Generate replacement token.
    new_raw_token = generate_refresh_token()

    replacement = RefreshToken(
        user_id=current.user_id,
        token_hash=hash_refresh_token(new_raw_token),
        family_id=current.family_id,
        expires_at=(
            now
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        ),
    )

    db.add(replacement)

    await db.flush()

    # Revoke old token and link its replacement.
    current.revoked_at = now
    current.replaced_by_id = replacement.id

    await db.flush()

    return current.user_id, new_raw_token


async def revoke_refresh_token(
    db: AsyncSession,
    raw_token: str,
) -> None:
    """
    Revoke a refresh token during logout.

    Unknown or already-revoked tokens are treated
    as successful idempotent logout operations.
    """

    token_hash = hash_refresh_token(raw_token)

    result = await db.execute(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    token_record = result.scalar_one_or_none()

    if (
        token_record is not None
        and token_record.revoked_at is None
    ):
        token_record.revoked_at = datetime.now(timezone.utc)

    await db.flush()


async def register_user(
    db: AsyncSession,
    email: str,
    password: str,
    username: str,
    display_name: str,
) -> User:
    email = email.strip().lower()
    username = username.strip()

    # Check for an existing email.
    result = await db.execute(
        select(User).where(
            User.email.ilike(email)
        )
    )

    if result.scalar_one_or_none():
        raise ValueError("Email is already registered")

    # Check for an existing username.
    result = await db.execute(
        select(Profile).where(
            Profile.username.ilike(username)
        )
    )

    if result.scalar_one_or_none():
        raise ValueError("Username is already taken")

    user = User(
        email=email,
        password_hash=hash_password(password),
    )

    profile = Profile(
        user=user,
        username=username,
        display_name=display_name.strip(),
    )

    db.add(user)
    db.add(profile)

    try:
        await db.flush()
    except IntegrityError:
        await db.rollback()
        raise ValueError(
            "Email or username is already registered"
        )

    return user
