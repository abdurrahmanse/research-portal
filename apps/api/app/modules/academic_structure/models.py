import uuid
from datetime import date

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

LEVELS = ("BACHELOR", "MASTER", "MPHIL", "PHD")


class Department(Record, Base):
    __tablename__ = "departments"
    code: Mapped[str] = mapped_column(String(16), unique=True)
    name: Mapped[str] = mapped_column(String(160))


class Program(Record, Base):
    __tablename__ = "programs"
    __table_args__ = (CheckConstraint(one_of("level", LEVELS), name="level_valid"),)
    department_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("departments.id"), index=True
    )
    code: Mapped[str] = mapped_column(String(24), unique=True)
    name: Mapped[str] = mapped_column(String(160))
    level: Mapped[str] = mapped_column(String(16))


class AcademicSession(Record, Base):
    __tablename__ = "academic_sessions"
    name: Mapped[str] = mapped_column(String(32), unique=True)
    starts_on: Mapped[date]
    ends_on: Mapped[date]
