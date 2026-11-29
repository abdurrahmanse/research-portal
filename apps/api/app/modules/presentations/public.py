import uuid
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.presentations.models import Presentation


async def upcoming(
    db: AsyncSession,
    project_ids: Select[uuid.UUID],
    after: datetime,
    limit: int,
) -> Sequence[Presentation]:
    query = (
        select(Presentation)
        .where(
            Presentation.project_id.in_(project_ids),
            Presentation.status == "SCHEDULED",
            Presentation.scheduled_at >= after,
        )
        .order_by(Presentation.scheduled_at)
        .limit(limit)
    )
    return (await db.scalars(query)).all()


__all__ = ["upcoming"]
