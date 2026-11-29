import uuid
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.documents.models import DOCUMENT_KINDS, Document, DocumentVersion
from app.modules.documents.storage import LocalStorage, inspect


async def has_kind(db: AsyncSession, project_id: uuid.UUID, kind: str) -> bool:
    return bool(
        await db.scalar(
            select(Document.id).where(
                Document.project_id == project_id, Document.kind == kind
            )
        )
    )


async def add_version(
    db: AsyncSession,
    storage_root: Path,
    document: Document,
    file_name: str,
    content: bytes,
    uploaded_by: str,
) -> DocumentVersion:
    """Stores the file, then adds the row to the caller's transaction."""
    name, content_type = inspect(file_name, content)
    latest = await db.scalar(
        select(DocumentVersion.version_no)
        .where(DocumentVersion.document_id == document.id)
        .order_by(DocumentVersion.version_no.desc())
        .limit(1)
    )
    key, digest = await LocalStorage(storage_root).save(content)
    version = DocumentVersion(
        document_id=document.id,
        version_no=(latest or 0) + 1,
        file_name=name,
        content_type=content_type,
        size_bytes=len(content),
        sha256=digest,
        storage_key=key,
        uploaded_by=uploaded_by,
    )
    db.add(version)
    return version


async def new_document(
    db: AsyncSession, project_id: uuid.UUID, kind: str, title: str
) -> Document:
    document = Document(id=uuid.uuid4(), project_id=project_id, kind=kind, title=title)
    db.add(document)
    await db.flush()
    return document


__all__ = ["DOCUMENT_KINDS", "add_version", "has_kind", "new_document"]
