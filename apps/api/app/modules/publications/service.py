import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.publications.models import Publication
from app.modules.publications.repository import PublicationRepository
from app.modules.publications.schemas import (
    PublicationIn,
    PublicationOut,
    PublicationStatusIn,
)
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.schemas import Created, Page


async def list_publications(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[PublicationOut]:
    return await research.record_page(db, user, Publication, PublicationOut, filters)


async def add(db: AsyncSession, user: Principal, body: PublicationIn) -> Created:
    await research.require_edit(db, user, body.project_id)
    item = Publication(id=uuid.uuid4(), **body.model_dump())
    db.add(item)
    research.record_change(
        db,
        user,
        body.project_id,
        "publication.added",
        f"Publication added: {body.title}",
        target_type="publication",
        target_id=item.id,
    )
    await db.commit()
    return Created(id=item.id)


async def set_status(
    db: AsyncSession,
    user: Principal,
    publication_id: uuid.UUID,
    body: PublicationStatusIn,
) -> None:
    item = await PublicationRepository(db).get(publication_id)
    await research.require_edit(db, user, item.project_id)
    item.status = body.status
    item.published_on = body.published_on or item.published_on
    label = body.status.replace("_", " ").lower()
    workflow.record_event(
        db,
        item.project_id,
        "publication.status",
        f"Publication is now {label}",
        user.name,
    )
    await db.commit()
