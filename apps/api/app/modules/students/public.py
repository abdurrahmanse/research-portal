import uuid
from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.students.models import Enrollment, Student


@dataclass(frozen=True, slots=True)
class EnrolledStudent:
    enrollment_id: uuid.UUID
    student_id: uuid.UUID
    name: str
    student_no: str
    program_id: uuid.UUID
    session_id: uuid.UUID
    status: str


async def enrolled(
    db: AsyncSession, enrollment_ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, EnrolledStudent]:
    rows = await db.execute(
        select(Enrollment, Student.name)
        .join(Student, Student.id == Enrollment.student_id)
        .where(Enrollment.id.in_(set(enrollment_ids)))
    )
    return {
        e.id: EnrolledStudent(
            e.id, e.student_id, name, e.student_no, e.program_id, e.session_id, e.status
        )
        for e, name in rows
    }


def matching_enrollment_ids(term: str) -> Select[uuid.UUID]:
    """Enrollments whose student ID starts with, or student name contains, `term`."""
    return (
        select(Enrollment.id)
        .join(Student, Student.id == Enrollment.student_id)
        .where(
            or_(
                Enrollment.student_no.istartswith(term, autoescape=True),
                Student.name.icontains(term, autoescape=True),
            )
        )
    )


def student_ids_of_enrollments(
    enrollment_ids: Select[uuid.UUID],
) -> Select[uuid.UUID]:
    return select(Enrollment.student_id).where(Enrollment.id.in_(enrollment_ids))


def enrollment_ids_of(student_id: uuid.UUID) -> Select[uuid.UUID]:
    return select(Enrollment.id).where(Enrollment.student_id == student_id)


__all__ = [
    "EnrolledStudent",
    "enrolled",
    "enrollment_ids_of",
    "matching_enrollment_ids",
    "student_ids_of_enrollments",
]
