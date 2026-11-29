import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

STAGE_TYPES = (
    "SUBMISSION",
    "PRESENTATION",
    "COMMITTEE_REVIEW",
    "EVALUATION",
    "APPROVAL",
    "PROGRESS",
)
STAGE_STATUSES = (
    "LOCKED",
    "OPEN",
    "SUBMITTED",
    "REVISION_REQUIRED",
    "APPROVED",
    "REJECTED",
)


class WorkflowTemplate(Record, Base):
    __tablename__ = "workflow_templates"
    __table_args__ = (UniqueConstraint("name", "version"),)
    name: Mapped[str] = mapped_column(String(120))
    level: Mapped[str] = mapped_column(String(16))
    version: Mapped[int] = mapped_column(default=1)
    is_active: Mapped[bool] = mapped_column(default=True)


class StageDefinition(Record, Base):
    __tablename__ = "stage_definitions"
    __table_args__ = (
        UniqueConstraint("template_id", "position"),
        CheckConstraint(one_of("stage_type", STAGE_TYPES), name="stage_type_valid"),
    )
    template_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workflow_templates.id"), index=True
    )
    position: Mapped[int]
    name: Mapped[str] = mapped_column(String(120))
    stage_type: Mapped[str] = mapped_column(String(24))
    required_document: Mapped[str | None] = mapped_column(String(24))


class StageInstance(Record, Base):
    __tablename__ = "stage_instances"
    __table_args__ = (
        UniqueConstraint("project_id", "definition_id"),
        CheckConstraint(one_of("status", STAGE_STATUSES), name="status_valid"),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    definition_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("stage_definitions.id"))
    status: Mapped[str] = mapped_column(String(24), default="LOCKED")
    attempt: Mapped[int] = mapped_column(default=1)
    row_version: Mapped[int] = mapped_column(default=1)
    # Optimistic locking: simultaneous decisions cannot overwrite each other.
    __mapper_args__ = {"version_id_col": row_version}  # noqa: RUF012


class CaseEvent(Record, Base):
    """A project's timeline. Append-only (database trigger)."""

    __tablename__ = "case_events"
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    kind: Mapped[str] = mapped_column(String(48))
    message: Mapped[str] = mapped_column(Text)
    actor_name: Mapped[str] = mapped_column(String(120))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
