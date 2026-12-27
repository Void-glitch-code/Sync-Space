
from uuid import UUID

from pydantic import BaseModel

from app.core.permissions import PlatformRole


class AdminIdentityResponse(BaseModel):
    user_id: UUID
    platform_role: PlatformRole


class AdminOverviewStats(BaseModel):
    total_users: int
    active_users: int
    suspended_users: int
    verified_users: int
    unverified_users: int
    new_users_30d: int


class AdminOverviewResponse(BaseModel):
    message: str
    identity: AdminIdentityResponse
    stats: AdminOverviewStats
