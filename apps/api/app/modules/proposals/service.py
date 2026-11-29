import uuid
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.proposals.models import Proposal
from app.modules.proposals.repository import ProposalRepository
from app.modules.proposals.schemas import ProposalIn, ProposalOut
from app.modules.research import public as research
from app.shared.schemas import Created, Page


async def list_proposals(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[ProposalOut]:
    return await research.record_page(db, user, Proposal, ProposalOut, filters)


async def submit(db: AsyncSession, user: Principal, body: ProposalIn) -> Created:
    await research.require_edit(db, user, body.project_id)
    latest = await ProposalRepository(db).latest_revision(body.project_id)
    item = Proposal(
        id=uuid.uuid4(),
        **body.model_dump(),
        revision=latest + 1,
        submitted_on=date.today(),
    )
    db.add(item)
    research.record_change(
        db,
        user,
        body.project_id,
        "proposal.submitted",
        f"Proposal revision {item.revision} submitted",
        target_type="proposal",
        target_id=item.id,
    )
    await db.commit()
    return Created(id=item.id)
