import uuid
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import Field
from sqlalchemy import select

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.proposals.models import Proposal
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Page

router = APIRouter(prefix="/proposals", tags=["proposals"])


class ProposalOut(ProjectRecordOut):
    revision: int
    title: str
    summary: str
    status: str
    submitted_on: date


class ProposalIn(Input):
    project_id: uuid.UUID
    title: str = Field(min_length=8, max_length=300)
    summary: str = Field(min_length=20, max_length=6000)


@router.get("")
async def list_proposals(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[ProposalOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, Proposal, **filters.kwargs
    )
    return Page(
        items=research.present(ProposalOut, rows, projects), next_cursor=next_cursor
    )


@router.post("", status_code=201)
async def submit_proposal(body: ProposalIn, user: CurrentUser, db: Database) -> Created:
    await research.require_edit(db, user, body.project_id)
    latest = await db.scalar(
        select(Proposal.revision)
        .where(Proposal.project_id == body.project_id)
        .order_by(Proposal.revision.desc())
        .limit(1)
    )
    item = Proposal(
        id=uuid.uuid4(),
        **body.model_dump(),
        revision=(latest or 0) + 1,
        submitted_on=date.today(),
    )
    db.add(item)
    workflow.record_event(
        db,
        body.project_id,
        "proposal.submitted",
        f"Proposal revision {item.revision} submitted",
        user.name,
    )
    audit.record(
        db,
        "proposal.submitted",
        actor_id=user.id,
        target_type="proposal",
        target_id=str(item.id),
    )
    await db.commit()
    return Created(id=item.id)
