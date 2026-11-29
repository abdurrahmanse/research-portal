import uuid
from datetime import date
from typing import Any

from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

OUTCOMES = ("APPROVED", "CONDITIONAL", "REVISION_REQUIRED", "REJECTED")


class Decision(Record, Base):
    __tablename__ = "decisions"
    __table_args__ = (
        CheckConstraint(one_of("outcome", OUTCOMES), name="outcome_valid"),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    stage_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("stage_instances.id"), index=True
    )
    stage_name: Mapped[str] = mapped_column(String(120))
    attempt: Mapped[int]
    committee_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("committees.id"))
    outcome: Mapped[str] = mapped_column(String(24))
    comment: Mapped[str] = mapped_column(Text)
    resolution_no: Mapped[str | None] = mapped_column(String(60))
    # Who decided and who entered it are recorded separately.
    decided_by: Mapped[str] = mapped_column(String(160))
    recorded_by: Mapped[str] = mapped_column(String(120))
    decided_on: Mapped[date]
    # The committee exactly as it was at this moment.
    roster: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
