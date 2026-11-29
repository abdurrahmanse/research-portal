import uuid
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record


class ProgressReport(Record, Base):
    __tablename__ = "progress_reports"
    __table_args__ = (
        CheckConstraint("percent BETWEEN 0 AND 100", name="percent_valid"),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    period: Mapped[str] = mapped_column(String(60))
    summary: Mapped[str] = mapped_column(Text)
    percent: Mapped[int]
    feedback: Mapped[str] = mapped_column(Text, default="")
    submitted_on: Mapped[date]
