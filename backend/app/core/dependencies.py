
from collections.abc import Callable

from fastapi import Depends, HTTPException, Request, status

from app.core.permissions import Permission
from app.core.security import Principal
from app.modules.admin.permissions import has_platform_permission


async def get_current_principal(request: Request) -> Principal:
    """
    Authentication integration point.

    The future JWT authentication layer must set:
        request.state.principal = Principal(...)
    """

    principal = getattr(request.state, "principal", None)

    if principal is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not isinstance(principal, Principal):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication context",
        )

    if not principal.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive account",
        )

    return principal


def require_platform_permission(
    permission: Permission,
) -> Callable:

    async def permission_dependency(
        principal: Principal = Depends(get_current_principal),
    ) -> Principal:

        if not has_platform_permission(
            principal.platform_role,
            permission,
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient platform permissions",
            )

        return principal

    return permission_dependency
