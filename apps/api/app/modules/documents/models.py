import uuid

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database import Base
from app.shared.db import Record, one_of

DOCUMENT_KINDS = (
    "PROPOSAL",
    "PRESENTATION",
    "PROGRESS_REPORT",
    "THESIS",
    "SIMILARITY_REPORT",
    "PAPER",
    "MINUTES",
    "OTHER",
)


class Document(Record, Base):
    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint(one_of("kind", DOCUMENT_KINDS), name="kind_valid"),
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_projects.id"), index=True
    )
    kind: Mapped[str] = mapped_column(String(24))
    title: Mapped[str] = mapped_column(String(200))


class DocumentVersion(Record, Base):
    """Never overwritten: every upload adds a version."""

    __tablename__ = "document_versions"
    __table_args__ = (UniqueConstraint("document_id", "version_no"),)
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id"), index=True
    )
    version_no: Mapped[int]
    file_name: Mapped[str] = mapped_column(String(200))
    content_type: Mapped[str] = mapped_column(String(120))
    size_bytes: Mapped[int]
    sha256: Mapped[str] = mapped_column(String(64))
    storage_key: Mapped[str] = mapped_column(String(80), unique=True)
    uploaded_by: Mapped[str] = mapped_column(String(120))
