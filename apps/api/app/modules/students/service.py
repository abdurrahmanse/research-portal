import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Permission, Principal
from app.modules.faculty import public as faculty
from app.modules.research import public as research
from app.modules.students.models import Enrollment, Student
from app.modules.students.presenter import present
from app.modules.students.repository import StudentRepository
from app.modules.students.schemas import StudentIn, StudentOut
from app.shared.db import conflict, forbidden
from app.shared.schemas import Created, Page


async def list_students(
    db: AsyncSession,
    user: Principal,
    *,
    term: str | None,
    program_id: uuid.UUID | None,
    cursor: str | None,
    limit: int,
) -> Page[StudentOut]:
    rows, next_cursor = await StudentRepository(db).page(
        within=await research.visible_student_ids(db, user),
        term=term,
        program_id=program_id,
        cursor=cursor,
        limit=limit,
    )
    return Page(items=await present(db, rows), next_cursor=next_cursor)


async def get(db: AsyncSession, user: Principal, student_id: uuid.UUID) -> StudentOut:
    within = await research.visible_student_ids(db, user)
    student = await StudentRepository(db).find_visible(student_id, within)
    return (await present(db, [student]))[0]


async def _require_own_department(
    db: AsyncSession, actor: Principal, department_id: uuid.UUID
) -> None:
    if Permission.RESEARCH_VIEW_ALL in actor.permissions:
        return
    profile = await faculty.profile_for_user(db, actor.id)
    if profile is None or profile.department_id != department_id:
        raise forbidden()


async def create(db: AsyncSession, actor: Principal, body: StudentIn) -> Created:
    program = await academic.require_program(db, body.program_id)
    await _require_own_department(db, actor, program.department_id)
    student = Student(
        id=uuid.uuid4(), name=body.name, email=body.email, phone=body.phone
    )
    db.add(student)
    try:
        await db.flush()
        db.add(
            Enrollment(
                student_id=student.id,
                program_id=body.program_id,
                session_id=body.session_id,
                student_no=body.student_no.upper(),
            )
        )
        audit.record(
            db,
            "student.created",
            actor_id=actor.id,
            target_type="student",
            target_id=str(student.id),
        )
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise conflict("That student ID or session is not valid.") from error
    return Created(id=student.id)
