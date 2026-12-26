
from app.core.permissions import PlatformRole, Permission
from app.modules.admin.permissions import has_platform_permission


def test_user_cannot_suspend_users():
    assert not has_platform_permission(
        PlatformRole.USER,
        Permission.SUSPEND_USERS,
    )


def test_admin_can_review_reports():
    assert has_platform_permission(
        PlatformRole.ADMIN,
        Permission.REVIEW_REPORTS,
    )


def test_admin_cannot_manage_other_admins():
    assert not has_platform_permission(
        PlatformRole.ADMIN,
        Permission.MANAGE_ADMINS,
    )


def test_super_admin_can_manage_admins():
    assert has_platform_permission(
        PlatformRole.SUPER_ADMIN,
        Permission.MANAGE_ADMINS,
    )
