
from dataclasses import dataclass
from uuid import UUID

from app.core.permissions import PlatformRole


@dataclass(frozen=True)
class Principal:
    user_id: UUID
    platform_role: PlatformRole
    is_active: bool = True
