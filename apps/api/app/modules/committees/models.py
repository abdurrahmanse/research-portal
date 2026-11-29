import uuid
from datetime import date

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

MEMBER_ROLES = ("CHAIR", "MEMBER")


class Committee(Record, Base):
    __tablename__ = "committees"
    name: Mapped[str] = mapped_column(String(160), unique=True)
    # Committee types are configurable pending university confirmation.
    kind: Mapped[str] = mapped_column(String(40))
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("departments.id")
    )


class CommitteeMember(Record, Base):
    __tablename__ = "committee_members"
    __table_args__ = (
        CheckConstraint(one_of("role", MEMBER_ROLES), name="role_valid"),
        Index(
            "uq_committee_members_current",
            "committee_id",
            "faculty_id",
            unique=True,
            postgresql_where=text("ended_on IS NULL"),
        ),
    )
    committee_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("committees.id"), index=True
    )
    faculty_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("faculty_profiles.id"), index=True
    )
    role: Mapped[str] = mapped_column(String(16))
    started_on: Mapped[date]
    ended_on: Mapped[date | None]


class ProjectCommittee(Record, Base):
    """A committee's mandate over one project. Membership alone grants nothing."""

    __tablename__ = "project_committees"
    __table_args__ = (UniqueConstraint("project_id", "committee_id"),)
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    committee_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("committees.id"), index=True
    )
