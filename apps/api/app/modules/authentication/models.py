import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base


class Role(StrEnum):
    """Account-wide roles. Supervisor and committee roles belong to a project or
    committee, and arrive with M06 and M10."""

    SUPER_ADMIN = "SUPER_ADMIN"
    RESEARCH_ADMINISTRATOR = "RESEARCH_ADMINISTRATOR"
    DEPARTMENT_COORDINATOR = "DEPARTMENT_COORDINATOR"
    FACULTY = "FACULTY"
    RESEARCH_OFFICE_STAFF = "RESEARCH_OFFICE_STAFF"


class AccountStatus(StrEnum):
    PENDING_APPROVAL = "PENDING_APPROVAL"
    ACTIVE = "ACTIVE"
    REJECTED = "REJECTED"
    SUSPENDED = "SUSPENDED"


def _one_of(column: str, values: type[StrEnum]) -> str:
    return f"{column} IN ({', '.join(repr(item.value) for item in values)})"


def _timestamp() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint(_one_of("status", AccountStatus), name="status_valid"),
        Index(None, "status", "created_at", "id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(24))
    # Suggested by the invitation; roles are granted only at approval.
    proposed_role: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = _timestamp()
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class RoleAssignment(Base):
    """History is kept: a role is ended with `revoked_at`, never deleted."""

    __tablename__ = "role_assignments"
    __table_args__ = (
        CheckConstraint(_one_of("role", Role), name="role_valid"),
        Index(
            "uq_role_assignments_active",
            "user_id",
            "role",
            unique=True,
            postgresql_where=text("revoked_at IS NULL"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True
    )
    role: Mapped[str] = mapped_column(String(32))
    # Null when an operator used the command line.
    granted_by: Mapped[uuid.UUID | None]
    granted_at: Mapped[datetime] = _timestamp()
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class TeacherInvitation(Base):
    """Only an email with an open invitation can register."""

    __tablename__ = "teacher_invitations"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint(_one_of("proposed_role", Role), name="proposed_role_valid"),
        Index(
            "uq_teacher_invitations_unused_email",
            "email",
            unique=True,
            postgresql_where=text("registered_at IS NULL AND revoked_at IS NULL"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(320))
    proposed_role: Mapped[str] = mapped_column(String(32))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    registered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = _timestamp()


class _OwnedToken:
    """Shared columns. Only the SHA-256 of each random token is stored."""

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class UserSession(_OwnedToken, Base):
    __tablename__ = "user_sessions"

    ip_address: Mapped[str | None] = mapped_column(String(64))
    user_agent: Mapped[str | None] = mapped_column(String(400))


class TrustedDevice(_OwnedToken, Base):
    __tablename__ = "trusted_devices"

    user_agent: Mapped[str | None] = mapped_column(String(400))
