import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record


class FacultyProfile(Record, Base):
    """A teacher. `user_id` links the sign-in account when one exists."""

    __tablename__ = "faculty_profiles"
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id"), unique=True
    )
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    designation: Mapped[str] = mapped_column(String(80))
    department_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("departments.id"), index=True
    )
    is_external: Mapped[bool] = mapped_column(default=False)
