
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.database.session import AsyncSessionLocal
from app.modules.users.models import User
from app.modules.auth.models import RefreshToken
from app.modules.auth.security import hash_refresh_token
from app.modules.auth.service import (
    issue_refresh_token,
    rotate_refresh_token,
)
from app.modules.auth.exceptions import RefreshTokenReuseError
from app.modules.auth.service import rotate_refresh_token


@pytest.mark.asyncio
async def test_issue_refresh_token():
    async with AsyncSessionLocal() as db:
        user = User(
            email=f"{uuid4()}@syncspace.test",
            password_hash="integration-test-hash",
        )

        db.add(user)
        await db.flush()

        raw_token = await issue_refresh_token(db, user.id)
        await db.commit()

        result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash
                == hash_refresh_token(raw_token)
            )
        )

        record = result.scalar_one()

        assert record.user_id == user.id
        assert record.token_hash != raw_token
        assert record.revoked_at is None

        user_id = user.id

        await db.delete(user)
        await db.commit()

        assert user_id is not None


@pytest.mark.asyncio
async def test_refresh_token_rotation():
    async with AsyncSessionLocal() as db:
        user = User(
            email=f"{uuid4()}@syncspace.test",
            password_hash="integration-test-hash",
        )

        db.add(user)
        await db.flush()

        user_id = user.id

        old_token = await issue_refresh_token(db, user_id)
        await db.commit()

        rotated_user_id, new_token = await rotate_refresh_token(
            db,
            old_token,
        )

        await db.commit()

        assert rotated_user_id == user_id
        assert new_token != old_token

        old_result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash
                == hash_refresh_token(old_token)
            )
        )

        old_record = old_result.scalar_one()

        new_result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash
                == hash_refresh_token(new_token)
            )
        )

        new_record = new_result.scalar_one()

        assert old_record.revoked_at is not None
        assert old_record.replaced_by_id == new_record.id
        assert new_record.revoked_at is None

        await db.delete(user)
        await db.commit()

@pytest.mark.asyncio
async def test_refresh_token_reuse_revokes_family():
    async with AsyncSessionLocal() as db:
        user = User(
            email=f"{uuid4()}@syncspace.test",
            password_hash="integration-test-hash",
        )

        db.add(user)
        await db.flush()

        old_token = await issue_refresh_token(db, user.id)
        await db.commit()

        # First use: valid rotation.
        _, replacement_token = await rotate_refresh_token(
            db, old_token
        )
        await db.commit()

        # Second use: the old token must be rejected.
        with pytest.raises(RefreshTokenReuseError):
            await rotate_refresh_token(db, old_token)

        # Both tokens in the family must now be revoked.
        result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.family_id
                == select(RefreshToken.family_id)
                .where(
                    RefreshToken.token_hash
                    == hash_refresh_token(old_token)
                )
                .scalar_subquery()
            )
        )

        family = result.scalars().all()

        assert len(family) == 2
        assert all(token.revoked_at is not None for token in family)

        await db.delete(user)
        await db.commit()