import uuid
from typing import Annotated

from fastapi import APIRouter, Query

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.research import public as research
from app.modules.students import public as students
from app.shared.schemas import Output

router = APIRouter(prefix="/search", tags=["search"])


class StudentHit(Output):
    student_id: uuid.UUID
    name: str
    student_no: str


class ProjectHit(Output):
    id: uuid.UUID
    code: str
    title: str
    status: str


class Results(Output):
    students: list[StudentHit]
    projects: list[ProjectHit]


@router.get("")
async def search(
    user: CurrentUser,
    db: Database,
    q: Annotated[str, Query(min_length=2, max_length=80)],
) -> Results:
    """Permission-filtered, including the previews."""
    visible = await research.visible_enrollment_ids(db, user)
    matches = students.matching_enrollment_ids(q)
    ids = (
        await db.scalars(
            matches.where(matches.selected_columns[0].in_(visible)).limit(20)
        )
    ).all()
    found = await students.enrolled(db, ids)
    return Results(
        students=[
            StudentHit(student_id=e.student_id, name=e.name, student_no=e.student_no)
            for e in sorted(found.values(), key=lambda e: e.student_no)
        ],
        projects=[
            ProjectHit.model_validate(p, from_attributes=True)
            for p in await research.search(db, user, q, 20)
        ],
    )
