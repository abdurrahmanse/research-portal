import uuid
from datetime import UTC, datetime

from fastapi import APIRouter

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.presentations import public as presentations
from app.modules.publications import public as publications
from app.modules.research import public as research
from app.modules.students import public as students
from app.modules.workflow import public as workflow
from app.shared.schemas import Output

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


class Activity(Output):
    project_id: uuid.UUID
    project_code: str
    message: str
    actor_name: str
    occurred_at: datetime


class Upcoming(Output):
    project_id: uuid.UUID
    project_code: str
    kind: str
    scheduled_at: datetime
    venue: str


class Pending(Output):
    project_id: uuid.UUID
    project_code: str
    stage_name: str


class Dashboard(Output):
    projects_total: int
    students_total: int
    publications_published: int
    by_status: dict[str, int]
    by_year: dict[str, int]
    by_department: dict[str, int]
    by_program: dict[str, int]
    # Active research only.
    by_stage: dict[str, int]
    pending: list[Pending]
    upcoming: list[Upcoming]
    activity: list[Activity]


@router.get("")
async def dashboard(user: CurrentUser, db: Database) -> Dashboard:
    scope = await research.visible_ids(db, user)
    stats = await research.statistics(db, user)
    students_total = await students.count_students(
        db, await research.visible_enrollment_ids(db, user)
    )
    departments, programs = await research.counts_by_department_and_program(db, user)
    by_stage = await workflow.current_stage_counts(
        db, await research.active_ids(db, user)
    )
    waiting = await workflow.submitted(db, scope)
    upcoming = await presentations.upcoming(db, scope, datetime.now(UTC), 6)
    events = await workflow.timeline(db, scope, 10)
    mentioned = [s.project_id for s in waiting]
    mentioned += [p.project_id for p in upcoming]
    mentioned += [e.project_id for e in events]
    names = await research.briefs(db, mentioned)
    return Dashboard(
        projects_total=sum(stats["status"].values()),
        students_total=students_total,
        publications_published=await publications.published_count(db, scope),
        by_status=stats["status"],
        by_year=stats["year"],
        by_department=departments,
        by_program=programs,
        by_stage=by_stage,
        pending=[
            Pending(
                project_id=s.project_id,
                project_code=names[s.project_id].code,
                stage_name=s.name,
            )
            for s in waiting[:8]
        ],
        upcoming=[
            Upcoming(
                project_id=p.project_id,
                project_code=names[p.project_id].code,
                kind=p.kind,
                scheduled_at=p.scheduled_at,
                venue=p.venue,
            )
            for p in upcoming
        ],
        activity=[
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
