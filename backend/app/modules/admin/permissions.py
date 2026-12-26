
from app.core.permissions import PlatformRole, Permission


PLATFORM_ROLE_PERMISSIONS: dict[
    PlatformRole, set[Permission]
] = {
    PlatformRole.USER: set(),

    PlatformRole.ADMIN: {
        Permission.MANAGE_USERS,
        Permission.SUSPEND_USERS,
        Permission.REVIEW_REPORTS,
        Permission.MANAGE_COMMUNITIES,
        Permission.MANAGE_PROJECTS,
        Permission.VIEW_AUDIT_LOGS,
        Permission.VIEW_ADMIN_OVERVIEW,
    },

    PlatformRole.SUPER_ADMIN: set(Permission),
}


def has_platform_permission(
    role: PlatformRole,
    permission: Permission,
) -> bool:
    return permission in PLATFORM_ROLE_PERMISSIONS.get(role, set())
