
from uuid import UUID

from pydantic import BaseModel

from app.core.permissions import PlatformRole


class AdminIdentityResponse(BaseModel):
    user_id: UUID
    platform_role: PlatformRole


class AdminOverviewResponse(BaseModel):
    message: str
    identity: AdminIdentityResponse
