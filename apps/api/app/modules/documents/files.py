"""Creating documents and versions. The caller commits."""

import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.documents.models import Document, DocumentVersion
from app.modules.documents.repository import DocumentRepository
from app.modules.documents.storage import LocalStorage, inspect


async def new_document(
    db: AsyncSession, project_id: uuid.UUID, kind: str, title: str
) -> Document:
    document = Document(id=uuid.uuid4(), project_id=project_id, kind=kind, title=title)
    db.add(document)
    await db.flush()
    return document


async def add_version(
    db: AsyncSession,
    storage_root: Path,
    document: Document,
    file_name: str,
    content: bytes,
    uploaded_by: str,
) -> DocumentVersion:
    """Checks and stores the file, then adds its row."""
    name, content_type = inspect(file_name, content)
    latest = await DocumentRepository(db).latest_version_no(document.id)
    key, digest = await LocalStorage(storage_root).save(content)
    version = DocumentVersion(
        document_id=document.id,
        version_no=latest + 1,
        file_name=name,
        content_type=content_type,
        size_bytes=len(content),
        sha256=digest,
        storage_key=key,
        uploaded_by=uploaded_by,
    )
    db.add(version)
    return version
