import uuid
from datetime import date

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Sequence,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

PROJECT_STATUSES = ("ACTIVE", "ON_HOLD", "COMPLETED", "DISCONTINUED")


PROJECT_NUMBER = Sequence("research_project_number", metadata=Base.metadata)


class ResearchProject(Record, Base):
    __tablename__ = "research_projects"
    __table_args__ = (
        CheckConstraint(one_of("status", PROJECT_STATUSES), name="status_valid"),
        CheckConstraint(one_of("source", ("PORTAL", "LEGACY")), name="source_valid"),
    )
    code: Mapped[str] = mapped_column(String(32), unique=True)
    title: Mapped[str] = mapped_column(String(300), index=True)
    abstract: Mapped[str] = mapped_column(Text, default="")
    department_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("departments.id"), index=True
    )
    program_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("programs.id"), index=True)
    # The template version is pinned when the project starts.
    template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("workflow_templates.id"))
    status: Mapped[str] = mapped_column(String(16), default="ACTIVE", index=True)
    source: Mapped[str] = mapped_column(String(8), default="PORTAL")
    verified: Mapped[bool] = mapped_column(default=True)
    started_on: Mapped[date]
    completed_on: Mapped[date | None]


class ProjectStudent(Record, Base):
    __tablename__ = "project_students"
    __table_args__ = (UniqueConstraint("project_id", "enrollment_id"),)
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    enrollment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("enrollments.id"), index=True
    )
