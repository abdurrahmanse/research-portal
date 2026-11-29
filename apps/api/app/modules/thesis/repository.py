import uuid

from sqlalchemy import select

from app.modules.thesis.models import Thesis
from app.shared.repository import BaseRepository


class ThesisRepository(BaseRepository):
    async def of_project(self, project_id: uuid.UUID) -> Thesis | None:
        query = select(Thesis).where(Thesis.project_id == project_id)
        return await self.db.scalar(query)
