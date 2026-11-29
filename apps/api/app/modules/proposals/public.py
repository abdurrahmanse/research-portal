import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.proposals.models import Proposal


async def apply_decision(db: AsyncSession, project_id: uuid.UUID, status: str) -> None:
    """Marks the revision under review with the committee's outcome."""
    latest = await db.scalar(
        select(Proposal)
        .where(Proposal.project_id == project_id, Proposal.status == "SUBMITTED")
        .order_by(Proposal.revision.desc())
        .limit(1)
    )
    if latest:
        latest.status = status


__all__ = ["apply_decision"]
