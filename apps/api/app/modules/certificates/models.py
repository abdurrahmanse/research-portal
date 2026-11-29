import uuid
from datetime import date
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Sequence,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

KINDS = (
    "COMPLETION_CERTIFICATE",
    "ENROLLMENT_LETTER",
    "SUPERVISOR_APPLICATION",
    "EXTENSION_APPLICATION",
)


SERIAL_NUMBER = Sequence("issued_document_number", metadata=Base.metadata)


class IssuedDocument(Record, Base):
    __tablename__ = "issued_documents"
    __table_args__ = (
        CheckConstraint(one_of("kind", KINDS), name="kind_valid"),
        CheckConstraint(one_of("status", ("ISSUED", "REVOKED")), name="status_valid"),
        # One valid completion certificate per student and project.
        Index(
            "uq_issued_one_valid_certificate",
            "project_id",
            "student_id",
            unique=True,
            postgresql_where=text(
                "kind = 'COMPLETION_CERTIFICATE' AND status = 'ISSUED'"
            ),
        ),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id"), index=True)
    kind: Mapped[str] = mapped_column(String(32))
    serial_no: Mapped[str] = mapped_column(String(40), unique=True)
    verify_code: Mapped[str] = mapped_column(String(48), unique=True)
    # The facts at the time of issue. Later edits never change a certificate.
    snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(16), default="ISSUED")
    issued_by: Mapped[str] = mapped_column(String(120))
    issued_on: Mapped[date]
    revoked_reason: Mapped[str | None] = mapped_column(String(500))
