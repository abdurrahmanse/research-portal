import uuid

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.publications.models import Publication


async def published_count(db: AsyncSession, project_ids: Select[uuid.UUID]) -> int:
    return (
        await db.scalar(
            select(func.count()).where(
                Publication.project_id.in_(project_ids),
                Publication.status == "PUBLISHED",
            )
        )
        or 0
    )


__all__ = ["published_count"]
