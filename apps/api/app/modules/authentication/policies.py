"""Authentication rules and the central authorization policy.

Every protected operation in every module asks for a Permission. Later modules
add their permissions here and their record-level scope checks in their own
policies; none of them may skip this table.
"""

from collections.abc import Collection
from dataclasses import dataclass
from datetime import timedelta
from enum import StrEnum

from app.modules.authentication.models import Role

PASSWORD_MIN_LENGTH = 10
PASSWORD_MAX_LENGTH = 128
CODE_LENGTH = 6
CODE_TTL = timedelta(minutes=5)
CODE_MAX_ATTEMPTS = 5
CODE_RESEND_COOLDOWN = timedelta(seconds=60)
# Codes per address per window: protects inboxes and the email provider quota.
CODE_SEND_LIMIT = 5
CODE_SEND_WINDOW = timedelta(minutes=15)
LOGIN_CHALLENGE_TTL = timedelta(minutes=10)
PASSWORD_FAILURE_LIMIT = 10
PASSWORD_FAILURE_WINDOW = timedelta(minutes=15)
SESSION_TTL = timedelta(days=7)
PRIVILEGED_SESSION_TTL = timedelta(hours=8)
TRUSTED_DEVICE_TTL = timedelta(days=30)
INVITATION_TTL = timedelta(days=30)


class Permission(StrEnum):
    ACCOUNTS_VIEW = "accounts:view"
    ACCOUNTS_APPROVE = "accounts:approve"
    ACCOUNTS_SUSPEND = "accounts:suspend"
    INVITATIONS_MANAGE = "invitations:manage"
    STRUCTURE_MANAGE = "structure:manage"
    FACULTY_MANAGE = "faculty:manage"
    STUDENTS_MANAGE = "students:manage"
    # Create and manage research within the user's scope.
    RESEARCH_MANAGE = "research:manage"
    # See research of every department / of the user's own department.
    RESEARCH_VIEW_ALL = "research:view-all"
    RESEARCH_VIEW_DEPARTMENT = "research:view-department"
    COMMITTEES_MANAGE = "committees:manage"
    DECISIONS_RECORD = "decisions:record"
    CERTIFICATES_ISSUE = "certificates:issue"
    AUDIT_VIEW = "audit:view"


_RESEARCH_ADMINISTRATION = frozenset(
    {
        Permission.STRUCTURE_MANAGE,
        Permission.FACULTY_MANAGE,
        Permission.STUDENTS_MANAGE,
        Permission.RESEARCH_MANAGE,
        Permission.RESEARCH_VIEW_ALL,
        Permission.COMMITTEES_MANAGE,
        Permission.DECISIONS_RECORD,
        Permission.CERTIFICATES_ISSUE,
        Permission.AUDIT_VIEW,
    }
)

# Faculty get no account-wide research permission: access comes from being
# assigned to a project or to a committee that handles it.
_GRANTS: dict[Role, frozenset[Permission]] = {
    Role.SUPER_ADMIN: frozenset(Permission),
    Role.RESEARCH_ADMINISTRATOR: _RESEARCH_ADMINISTRATION,
    Role.DEPARTMENT_COORDINATOR: frozenset(
        {
            Permission.STUDENTS_MANAGE,
            Permission.RESEARCH_MANAGE,
            Permission.RESEARCH_VIEW_DEPARTMENT,
            Permission.COMMITTEES_MANAGE,
            Permission.DECISIONS_RECORD,
        }
    ),
    Role.FACULTY: frozenset(),
    Role.RESEARCH_OFFICE_STAFF: frozenset(
        {Permission.RESEARCH_VIEW_ALL, Permission.CERTIFICATES_ISSUE}
    ),
}

# Stronger authentication: a code at every sign-in and a short session.
PRIVILEGED_ROLES = frozenset({Role.SUPER_ADMIN, Role.RESEARCH_ADMINISTRATOR})


def permissions_for(roles: Collection[Role]) -> frozenset[Permission]:
    return frozenset().union(*(_GRANTS[role] for role in roles))


def is_privileged(roles: Collection[Role]) -> bool:
    return not PRIVILEGED_ROLES.isdisjoint(roles)


@dataclass(frozen=True, slots=True)
class RouteLimit:
    """Requests per client address."""

    limit: int
    window_seconds: int


SEND_CODE_LIMIT = RouteLimit(5, 60)
CHECK_LIMIT = RouteLimit(10, 60)
LOGIN_LIMIT = RouteLimit(10, 60)


def password_problem(password: str) -> str | None:
    if len(password) < PASSWORD_MIN_LENGTH:
        return f"Use at least {PASSWORD_MIN_LENGTH} characters"
    if len(password) > PASSWORD_MAX_LENGTH:
        return f"Use at most {PASSWORD_MAX_LENGTH} characters"
    if not any(c.isalpha() for c in password):
        return "Include at least one letter"
    if not any(c.isdigit() for c in password):
        return "Include at least one number"
    return None
