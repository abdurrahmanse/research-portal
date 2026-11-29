"""What other modules may use."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.documents.files import add_version, new_document
from app.modules.documents.models import DOCUMENT_KINDS
from app.modules.documents.repository import DocumentRepository


async def has_kind(db: AsyncSession, project_id: uuid.UUID, kind: str) -> bool:
    return await DocumentRepository(db).has_kind(project_id, kind)


__all__ = ["DOCUMENT_KINDS", "add_version", "has_kind", "new_document"]
