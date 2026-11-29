import uuid

from sqlalchemy import CheckConstraint, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

ENROLLMENT_STATUSES = ("ENROLLED", "GRADUATED", "WITHDRAWN")


class Student(Record, Base):
    """A record maintained by faculty. Students never sign in."""

    __tablename__ = "students"
    name: Mapped[str] = mapped_column(String(120), index=True)
    email: Mapped[str | None] = mapped_column(String(320))
    phone: Mapped[str | None] = mapped_column(String(32))


class Enrollment(Record, Base):
    __tablename__ = "enrollments"
    __table_args__ = (
        CheckConstraint(one_of("status", ENROLLMENT_STATUSES), name="status_valid"),
        # Supports prefix search on the student ID.
        Index(
            "ix_enrollments_student_no_prefix",
            "student_no",
            postgresql_ops={"student_no": "varchar_pattern_ops"},
        ),
    )
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id"), index=True)
    program_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("programs.id"), index=True)
    session_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("academic_sessions.id"))
    student_no: Mapped[str] = mapped_column(String(32), unique=True)
    status: Mapped[str] = mapped_column(String(16), default="ENROLLED")
