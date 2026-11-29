import uuid
from collections.abc import Sequence

from sqlalchemy import select

from app.modules.documents.models import Document, DocumentVersion
from app.shared.db import get_or_404
from app.shared.repository import BaseRepository


class DocumentRepository(BaseRepository):
    async def get(self, document_id: uuid.UUID) -> Document:
        return await get_or_404(self.db, Document, document_id)

    async def version(self, version_id: uuid.UUID) -> DocumentVersion:
        return await get_or_404(self.db, DocumentVersion, version_id)

    async def find(
        self, project_id: uuid.UUID, kind: str, title: str
    ) -> Document | None:
        query = select(Document).where(
            Document.project_id == project_id,
            Document.kind == kind,
            Document.title == title,
        )
        return await self.db.scalar(query)

    async def has_kind(self, project_id: uuid.UUID, kind: str) -> bool:
        query = select(Document.id).where(
            Document.project_id == project_id, Document.kind == kind
        )
        return await self.db.scalar(query.limit(1)) is not None

    async def latest_version_no(self, document_id: uuid.UUID) -> int:
        query = (
            select(DocumentVersion.version_no)
            .where(DocumentVersion.document_id == document_id)
            .order_by(DocumentVersion.version_no.desc())
            .limit(1)
        )
        return await self.db.scalar(query) or 0

    async def versions_of(
        self, document_ids: Sequence[uuid.UUID]
    ) -> Sequence[DocumentVersion]:
        query = (
            select(DocumentVersion)
            .where(DocumentVersion.document_id.in_(document_ids))
            .order_by(DocumentVersion.version_no.desc())
        )
        return (await self.db.scalars(query)).all()
