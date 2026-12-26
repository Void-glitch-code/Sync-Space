
from enum import Enum


class PlatformRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class CommunityRole(str, Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MODERATOR = "moderator"
    MEMBER = "member"


class ProjectRole(str, Enum):
    OWNER = "owner"
    CONTRIBUTOR = "contributor"


class Permission(str, Enum):
    # Platform administration
    MANAGE_USERS = "platform.users.manage"
    SUSPEND_USERS = "platform.users.suspend"
    REVIEW_REPORTS = "platform.reports.review"
    MANAGE_COMMUNITIES = "platform.communities.manage"
    MANAGE_PROJECTS = "platform.projects.manage"
    MANAGE_ADMINS = "platform.admins.manage"
    VIEW_AUDIT_LOGS = "platform.audit.view"
    VIEW_ADMIN_OVERVIEW = "platform.overview.view"

    # Community administration
    MANAGE_COMMUNITY = "community.manage"
    MANAGE_COMMUNITY_MEMBERS = "community.members.manage"
    MANAGE_CHANNELS = "community.channels.manage"
    MODERATE_COMMUNITY = "community.moderate"

    # Project administration
    MANAGE_PROJECT = "project.manage"
    MANAGE_CONTRIBUTORS = "project.contributors.manage"
    MODERATE_PROJECT = "project.moderate"
