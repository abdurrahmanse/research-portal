"""Totals and work lists over the research a user may see."""

from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Principal
from app.modules.dashboard.schemas import Activity, Dashboard, Pending, Upcoming
from app.modules.presentations import public as presentations
from app.modules.publications import public as publications
from app.modules.research import public as research
from app.modules.students import public as students
from app.modules.workflow import public as workflow

PENDING_LIMIT = 8
UPCOMING_LIMIT = 6
ACTIVITY_LIMIT = 10


async def _work_lists(
    db: AsyncSession, scope: Any
) -> tuple[list[Pending], list[Upcoming], list[Activity]]:
    waiting = await workflow.submitted(db, scope)
    upcoming: Sequence[Any] = await presentations.upcoming(
        db, scope, datetime.now(UTC), UPCOMING_LIMIT
    )
    events = await workflow.timeline(db, scope, ACTIVITY_LIMIT)
    mentioned = [s.project_id for s in waiting]
    mentioned += [p.project_id for p in upcoming]
    mentioned += [e.project_id for e in events]
    names = await research.briefs(db, mentioned)
    return (
        [
            Pending(
                project_id=s.project_id,
                project_code=names[s.project_id].code,
                stage_name=s.name,
            )
            for s in waiting[:PENDING_LIMIT]
        ],
        [
            Upcoming(
                project_id=p.project_id,
                project_code=names[p.project_id].code,
                kind=p.kind,
                scheduled_at=p.scheduled_at,
                venue=p.venue,
            )
            for p in upcoming
        ],
        [
            Activity(
                project_id=e.project_id,
                project_code=names[e.project_id].code,
                message=e.message,
                actor_name=e.actor_name,
                occurred_at=e.occurred_at,
            )
            for e in events
        ],
    )


async def overview(db: AsyncSession, user: Principal) -> Dashboard:
    scope = await research.visible_ids(db, user)
    stats = await research.statistics(db, user)
    students_total = await students.count_students(
        db, await research.visible_enrollment_ids(db, user)
    )
    departments, programs = await research.counts_by_department_and_program(db, user)
    by_stage = await workflow.current_stage_counts(
        db, await research.active_ids(db, user)
    )
    pending, upcoming, activity = await _work_lists(db, scope)
    return Dashboard(
        projects_total=sum(stats["status"].values()),
        students_total=students_total,
        publications_published=await publications.published_count(db, scope),
        by_status=stats["status"],
        by_year=stats["year"],
        by_department=departments,
        by_program=programs,
        by_stage=by_stage,
        pending=pending,
        upcoming=upcoming,
        activity=activity,
    )
