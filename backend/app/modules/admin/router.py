
from fastapi import APIRouter, Depends

from app.core.dependencies import require_platform_permission
from app.core.permissions import Permission
from app.core.security import Principal
from app.modules.admin.schemas import (
    AdminIdentityResponse,
    AdminOverviewResponse,
)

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
):
    return AdminOverviewResponse(
        message="Platform administration access verified",
        identity=AdminIdentityResponse(
            user_id=principal.user_id,
            platform_role=principal.platform_role,
        ),
    )
