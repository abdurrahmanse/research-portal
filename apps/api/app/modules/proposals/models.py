import uuid
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

STATUSES = ("SUBMITTED", "APPROVED", "REVISION_REQUIRED", "REJECTED")


class Proposal(Record, Base):
    """Each revision is a new row; earlier submissions are preserved."""

    __tablename__ = "proposals"
    __table_args__ = (
        UniqueConstraint("project_id", "revision"),
        CheckConstraint(one_of("status", STATUSES), name="status_valid"),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    revision: Mapped[int]
    title: Mapped[str] = mapped_column(String(300))
    summary: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(24), default="SUBMITTED")
    submitted_on: Mapped[date]
