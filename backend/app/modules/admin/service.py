
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import User


async def get_overview_stats(db: AsyncSession) -> dict[str, int]:
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)

    statement = select(
        func.count(User.id).label("total_users"),
        func.count(User.id)
        .filter(User.is_active.is_(True))
        .label("active_users"),
        func.count(User.id)
        .filter(User.is_active.is_(False))
        .label("suspended_users"),
        func.count(User.id)
        .filter(User.is_email_verified.is_(True))
        .label("verified_users"),
        func.count(User.id)
        .filter(User.is_email_verified.is_(False))
        .label("unverified_users"),
        func.count(User.id)
        .filter(User.created_at >= thirty_days_ago)
        .label("new_users_30d"),
    )

    result = await db.execute(statement)
    row = result.one()

    return {
        "total_users": row.total_users,
        "active_users": row.active_users,
        "suspended_users": row.suspended_users,
        "verified_users": row.verified_users,
        "unverified_users": row.unverified_users,
        "new_users_30d": row.new_users_30d,
    }
