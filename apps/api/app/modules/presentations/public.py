"""What other modules may use."""

import uuid
from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.presentations.models import Presentation
from app.modules.presentations.repository import PresentationRepository


async def upcoming(
    db: AsyncSession, project_ids: Select[uuid.UUID], after: datetime, limit: int
) -> Sequence[Presentation]:
    return await PresentationRepository(db).upcoming(project_ids, after, limit)


__all__ = ["upcoming"]
