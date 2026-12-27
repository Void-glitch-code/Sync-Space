
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import (
    get_current_principal,
    require_platform_permission,
)
from app.core.permissions import Permission
from app.core.security import Principal
from app.database.session import get_db
from app.modules.admin.schemas import (
    AdminIdentityResponse,
    AdminOverviewResponse,
    AdminOverviewStats,
)
from app.modules.admin.service import get_overview_stats

router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
)


@router.get(
    "/overview",
    response_model=AdminOverviewResponse,
)
async def get_admin_overview(
    principal: Principal = Depends(
        require_platform_permission(
            Permission.VIEW_ADMIN_OVERVIEW
        )
    ),
    db: AsyncSession = Depends(get_db),
):
    stats = await get_overview_stats(db)

    return AdminOverviewResponse(
        message="Platform administration access verified",
        identity=AdminIdentityResponse(
            user_id=principal.user_id,
            platform_role=principal.platform_role,
        ),
        stats=AdminOverviewStats(**stats),
    )
