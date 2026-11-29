import uuid
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

SUPERVISION_ROLES = ("SUPERVISOR", "CO_SUPERVISOR")


class SupervisionAssignment(Record, Base):
    """Reassignment ends one row and adds another, so history is kept."""

    __tablename__ = "supervision_assignments"
    __table_args__ = (
        CheckConstraint(one_of("role", SUPERVISION_ROLES), name="role_valid"),
        Index(
            "uq_supervision_one_active_supervisor",
            "project_id",
            unique=True,
            postgresql_where=text("role = 'SUPERVISOR' AND ended_on IS NULL"),
        ),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    faculty_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("faculty_profiles.id"), index=True
    )
    role: Mapped[str] = mapped_column(String(16))
    started_on: Mapped[date]
    ended_on: Mapped[date | None]
