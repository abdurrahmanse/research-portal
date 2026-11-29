"""Shared use cases for modules whose records belong to a research project."""

import uuid
from collections.abc import Awaitable, Callable, Iterable
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.authentication.public import Principal
from app.modules.research import public as research
from app.modules.research.records import Filters, present
from app.modules.workflow import public as workflow
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Page

# Returns, per row, the response fields that are not columns of the table.
Enrich = Callable[[list[Any]], Awaitable[Callable[[Any], dict[str, Any]]]]


async def record_page[T: ProjectRecordOut](
    db: AsyncSession,
    user: Principal,
    model: Any,
    schema: type[T],
    filters: Filters,
    *,
    where: Iterable[Any] = (),
    enrich: Enrich | None = None,
) -> Page[T]:
    """A page of records from the projects this user may see."""
    rows, next_cursor, projects = await research.scoped_page(
        db, user, model, where=where, **filters.kwargs
    )
    extra = await enrich(rows) if enrich else (lambda _: {})
    return Page(items=present(schema, rows, projects, extra), next_cursor=next_cursor)


def record_change(
    db: AsyncSession,
    user: Principal,
    project_id: uuid.UUID,
    action: str,
    message: str,
    *,
    target_type: str,
    target_id: uuid.UUID,
    details: dict[str, Any] | None = None,
) -> None:
    """The project's timeline entry and the audit entry for one change, in the
    caller's transaction."""
    workflow.record_event(db, project_id, action, message, user.name)
    audit.record(
        db,
        action,
        actor_id=user.id,
        target_type=target_type,
        target_id=str(target_id),
        details=details,
    )
