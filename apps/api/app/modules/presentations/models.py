import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

KINDS = ("PROPOSAL", "PROGRESS", "PRE_DEFENSE", "FINAL_DEFENSE")
STATUSES = ("SCHEDULED", "COMPLETED", "CANCELLED")


class Presentation(Record, Base):
    __tablename__ = "presentations"
    __table_args__ = (
        CheckConstraint(one_of("kind", KINDS), name="kind_valid"),
        CheckConstraint(one_of("status", STATUSES), name="status_valid"),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    committee_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("committees.id"))
    kind: Mapped[str] = mapped_column(String(24))
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    venue: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(16), default="SCHEDULED")
    remarks: Mapped[str] = mapped_column(Text, default="")
