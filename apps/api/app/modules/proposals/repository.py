import uuid

from sqlalchemy import select

from app.modules.proposals.models import Proposal
from app.shared.repository import BaseRepository


class ProposalRepository(BaseRepository):
    async def latest_revision(self, project_id: uuid.UUID) -> int:
        query = (
            select(Proposal.revision)
            .where(Proposal.project_id == project_id)
            .order_by(Proposal.revision.desc())
            .limit(1)
        )
        return await self.db.scalar(query) or 0

    async def under_review(self, project_id: uuid.UUID) -> Proposal | None:
        query = (
            select(Proposal)
            .where(Proposal.project_id == project_id, Proposal.status == "SUBMITTED")
            .order_by(Proposal.revision.desc())
            .limit(1)
        )
        return await self.db.scalar(query)
