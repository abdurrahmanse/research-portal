import uuid
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

STATUSES = ("DRAFT", "SUBMITTED", "UNDER_EXAMINATION", "CORRECTIONS", "PASSED")


class Thesis(Record, Base):
    __tablename__ = "theses"
    __table_args__ = (CheckConstraint(one_of("status", STATUSES), name="status_valid"),)
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), unique=True
    )
    title: Mapped[str] = mapped_column(String(300))
    status: Mapped[str] = mapped_column(String(24), default="DRAFT")
    similarity_percent: Mapped[int | None]
    submitted_on: Mapped[date | None]
    defense_on: Mapped[date | None]
    completed_on: Mapped[date | None]
