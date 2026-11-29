import uuid
from collections import defaultdict
from collections.abc import Sequence
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from pydantic import Field
from sqlalchemy import ColumnElement, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal
from app.modules.faculty import public as faculty
from app.modules.research import public as research
from app.modules.students.models import Enrollment, Student
from app.shared.db import conflict, forbidden, get_or_404, paginate
from app.shared.schemas import Created, Input, Output, Page

router = APIRouter(prefix="/students", tags=["students"])
Manager = Annotated[Principal, Depends(require_permission(Permission.STUDENTS_MANAGE))]


class EnrollmentOut(Output):
    id: uuid.UUID
    student_no: str
    program_id: uuid.UUID
    program: str
    level: str
    session: str
    status: str


class StudentOut(Output):
    id: uuid.UUID
    name: str
    email: str | None
    phone: str | None
    enrollments: list[EnrollmentOut]


class StudentIn(Input):
    name: str = Field(min_length=2, max_length=120)
    email: str | None = Field(default=None, max_length=320)
    phone: str | None = Field(default=None, max_length=32)
    student_no: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9-]+$")
    program_id: uuid.UUID
    session_id: uuid.UUID


async def _scope(db: AsyncSession, user: Principal) -> ColumnElement[bool] | None:
    """Which students this user may see. None means every student."""
    if Permission.RESEARCH_VIEW_ALL in user.permissions:
        return None
    visible = await research.visible_enrollment_ids(db, user)
    rules: list[Any] = [
        Student.id.in_(select(Enrollment.student_id).where(Enrollment.id.in_(visible)))
    ]
    profile = await faculty.profile_for_user(db, user.id)
    if profile and Permission.RESEARCH_VIEW_DEPARTMENT in user.permissions:
        programs = academic.program_ids_of_department(profile.department_id)
        rules.append(
            Student.id.in_(
                select(Enrollment.student_id).where(Enrollment.program_id.in_(programs))
            )
        )
    return or_(*rules)


async def _out(db: AsyncSession, students: Sequence[Student]) -> list[StudentOut]:
    rows = (
        await db.scalars(
            select(Enrollment)
            .where(Enrollment.student_id.in_([s.id for s in students]))
            .order_by(Enrollment.created_at)
        )
    ).all()
    programs = await academic.programs_by_id(db, [e.program_id for e in rows])
    sessions = await academic.session_names(db, [e.session_id for e in rows])
    grouped: defaultdict[uuid.UUID, list[EnrollmentOut]] = defaultdict(list)
    for e in rows:
        grouped[e.student_id].append(
            EnrollmentOut(
                id=e.id,
                student_no=e.student_no,
                program_id=e.program_id,
                program=programs[e.program_id].code,
                level=programs[e.program_id].level,
                session=sessions[e.session_id],
                status=e.status,
            )
        )
    return [
        StudentOut(
            id=s.id,
            name=s.name,
            email=s.email,
            phone=s.phone,
            enrollments=grouped[s.id],
        )
        for s in students
    ]


@router.get("")
async def list_students(
    user: CurrentUser,
    db: Database,
    q: str | None = None,
    program_id: uuid.UUID | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> Page[StudentOut]:
    query = select(Student)
    scope = await _scope(db, user)
    if scope is not None:
        query = query.where(scope)
    if q:
        by_number = select(Enrollment.student_id).where(
            Enrollment.student_no.istartswith(q, autoescape=True)
        )
        query = query.where(
            or_(Student.name.icontains(q, autoescape=True), Student.id.in_(by_number))
        )
    if program_id:
        query = query.where(
            Student.id.in_(
                select(Enrollment.student_id).where(Enrollment.program_id == program_id)
            )
        )
    rows, next_cursor = await paginate(db, query, Student, cursor, limit)
    return Page(items=await _out(db, rows), next_cursor=next_cursor)


@router.get("/{student_id}")
async def get_student(
    student_id: uuid.UUID, user: CurrentUser, db: Database
) -> StudentOut:
    query = select(Student).where(Student.id == student_id)
    scope = await _scope(db, user)
    if scope is not None:
        query = query.where(scope)
    student = await db.scalar(query)
    if student is None:
        await get_or_404(db, Student, uuid.UUID(int=0))
    assert student is not None  # noqa: S101
    return (await _out(db, [student]))[0]


@router.post("", status_code=201)
async def create_student(body: StudentIn, actor: Manager, db: Database) -> Created:
    program = await academic.require_program(db, body.program_id)
    if Permission.RESEARCH_VIEW_ALL not in actor.permissions:
        profile = await faculty.profile_for_user(db, actor.id)
        if profile is None or profile.department_id != program.department_id:
            raise forbidden()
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
