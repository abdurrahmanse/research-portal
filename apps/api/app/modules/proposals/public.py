"""What other modules may use."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.proposals.repository import ProposalRepository


async def apply_decision(db: AsyncSession, project_id: uuid.UUID, status: str) -> None:
    """Marks the revision under review with the committee's outcome."""
    if proposal := await ProposalRepository(db).under_review(project_id):
        proposal.status = status


__all__ = ["apply_decision"]
