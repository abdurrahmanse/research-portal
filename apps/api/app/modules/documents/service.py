import uuid
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.authentication.public import Principal
from app.modules.documents import files
from app.modules.documents.models import Document
from app.modules.documents.repository import DocumentRepository
from app.modules.documents.schemas import DocumentOut, VersionOut
from app.modules.documents.storage import LocalStorage
from app.modules.research import public as research
from app.shared.db import conflict
from app.shared.schemas import Created, Page


@dataclass(frozen=True, slots=True)
class Upload:
    project_id: uuid.UUID
    kind: str
    title: str
    file_name: str
    content: bytes


@dataclass(frozen=True, slots=True)
class StoredFile:
    path: Path
    content_type: str
    file_name: str


async def list_documents(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[DocumentOut]:
    async def versions(rows: list[Any]) -> Callable[[Any], dict[str, Any]]:
        grouped: defaultdict[uuid.UUID, list[VersionOut]] = defaultdict(list)
        for item in await DocumentRepository(db).versions_of([r.id for r in rows]):
            grouped[item.document_id].append(VersionOut.model_validate(item))
        return lambda r: {"versions": grouped[r.id]}

    return await research.record_page(
        db, user, Document, DocumentOut, filters, enrich=versions
    )


async def upload(
    db: AsyncSession, user: Principal, storage_root: Path, item: Upload
) -> Created:
    """Uploading with the same kind and title adds a new version."""
    await research.require_edit(db, user, item.project_id)
    repo = DocumentRepository(db)
    document = await repo.find(item.project_id, item.kind, item.title)
    if document is None:
        document = await files.new_document(db, item.project_id, item.kind, item.title)
    version = await files.add_version(
        db, storage_root, document, item.file_name, item.content, user.name
    )
    research.record_change(
        db,
        user,
        item.project_id,
        "document.uploaded",
        f"{item.title} (version {version.version_no}) uploaded",
        target_type="document",
        target_id=document.id,
        details={"version": version.version_no},
    )
    await db.commit()
    return Created(id=document.id)


async def open_version(
    db: AsyncSession, user: Principal, storage_root: Path, version_id: uuid.UUID
) -> StoredFile:
    """Checks access and records the download."""
    repo = DocumentRepository(db)
    version = await repo.version(version_id)
    document = await repo.get(version.document_id)
    await research.require_view(db, user, document.project_id)
    path = LocalStorage(storage_root).path(version.storage_key)
    if not path.is_file():
        raise conflict("The file for this record is not available.")
    audit.record(
        db,
        "document.downloaded",
        actor_id=user.id,
        target_type="document_version",
        target_id=str(version.id),
    )
    await db.commit()
    return StoredFile(path, version.content_type, version.file_name)
