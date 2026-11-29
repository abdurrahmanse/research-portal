import uuid
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

STATUSES = (
    "DRAFT",
    "SUBMITTED",
    "UNDER_REVIEW",
    "ACCEPTED",
    "PUBLISHED",
    "REJECTED",
)


class Publication(Record, Base):
    __tablename__ = "publications"
    __table_args__ = (
        CheckConstraint(one_of("status", STATUSES), name="status_valid"),
        CheckConstraint(
            one_of("venue_type", ("JOURNAL", "CONFERENCE")), name="venue_valid"
        ),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    title: Mapped[str] = mapped_column(String(300))
    authors: Mapped[str] = mapped_column(String(500))
    venue: Mapped[str] = mapped_column(String(200))
    venue_type: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(16), default="DRAFT")
    doi: Mapped[str | None] = mapped_column(String(120))
    published_on: Mapped[date | None]
