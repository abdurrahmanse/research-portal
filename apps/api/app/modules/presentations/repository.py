import uuid
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from sqlalchemy import Select, select

from app.modules.presentations.models import Presentation
from app.shared.db import get_or_404
from app.shared.repository import BaseRepository


def scheduled_after(moment: datetime) -> list[Any]:
    """Conditions for presentations still to come."""
    return [Presentation.status == "SCHEDULED", Presentation.scheduled_at >= moment]


class PresentationRepository(BaseRepository):
    async def get(self, presentation_id: uuid.UUID) -> Presentation:
        return await get_or_404(self.db, Presentation, presentation_id)

    async def venue_taken(self, venue: str, at: datetime) -> bool:
        query = select(Presentation.id).where(
            Presentation.venue == venue,
            Presentation.scheduled_at == at,
            Presentation.status == "SCHEDULED",
        )
        return await self.db.scalar(query) is not None

    async def upcoming(
        self, project_ids: Select[uuid.UUID], after: datetime, limit: int
    ) -> Sequence[Presentation]:
        query = (
            select(Presentation)
            .where(Presentation.project_id.in_(project_ids), *scheduled_after(after))
            .order_by(Presentation.scheduled_at)
            .limit(limit)
        )
        return (await self.db.scalars(query)).all()
