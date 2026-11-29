import uuid

from sqlalchemy import Select, func, select

from app.modules.publications.models import Publication
from app.shared.db import get_or_404
from app.shared.repository import BaseRepository


class PublicationRepository(BaseRepository):
    async def get(self, publication_id: uuid.UUID) -> Publication:
        return await get_or_404(self.db, Publication, publication_id)

    async def count_published(self, project_ids: Select[uuid.UUID]) -> int:
        query = select(func.count()).where(
            Publication.project_id.in_(project_ids),
            Publication.status == "PUBLISHED",
        )
        return await self.db.scalar(query) or 0
