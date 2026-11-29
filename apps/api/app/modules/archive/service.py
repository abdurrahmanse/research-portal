"""Search across records. Every result passes the record-level access policy."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.archive.schemas import ProjectHit, Results, StudentHit
from app.modules.authentication.public import Principal
from app.modules.research import public as research
from app.modules.students import public as students

RESULT_LIMIT = 20


async def search(db: AsyncSession, user: Principal, term: str) -> Results:
    within = await research.visible_student_ids(db, user)
    found = await students.search(db, term, within, RESULT_LIMIT)
    projects = await research.search(db, user, term, RESULT_LIMIT)
    return Results(
        students=[
            StudentHit(student_id=e.student_id, name=e.name, student_no=e.student_no)
            for e in found
        ],
        projects=[ProjectHit.model_validate(p, from_attributes=True) for p in projects],
    )
