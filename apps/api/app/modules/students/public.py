import uuid
from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import Select, func, or_, select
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


def student_ids_where(
    *, enrollment_ids: Select[uuid.UUID], program_ids: Select[uuid.UUID] | None
) -> Select[uuid.UUID]:
    """Students with a listed enrollment, or enrolled in a listed program."""
    rules = [Enrollment.id.in_(enrollment_ids)]
    if program_ids is not None:
        rules.append(Enrollment.program_id.in_(program_ids))
    return select(Enrollment.student_id).where(or_(*rules))


async def count_students(db: AsyncSession, enrollment_ids: Select[uuid.UUID]) -> int:
    """People, not enrollments."""
    query = select(func.count(func.distinct(Enrollment.student_id))).where(
        Enrollment.id.in_(enrollment_ids)
    )
    return await db.scalar(query) or 0


async def search(
    db: AsyncSession, term: str, within: Select[uuid.UUID] | None, limit: int
) -> list[EnrolledStudent]:
    """By student ID prefix or name. `within` limits the student ids."""
    query = matching_enrollment_ids(term)
    if within is not None:
        query = query.where(Enrollment.student_id.in_(within))
    ids = await db.scalars(query.order_by(Enrollment.student_no).limit(limit))
    found = await enrolled(db, list(ids))
    return sorted(found.values(), key=lambda item: item.student_no)


def enrollment_ids_of(student_id: uuid.UUID) -> Select[uuid.UUID]:
    return select(Enrollment.id).where(Enrollment.student_id == student_id)


__all__ = [
    "EnrolledStudent",
    "count_students",
    "enrolled",
    "enrollment_ids_of",
    "matching_enrollment_ids",
    "search",
    "student_ids_of_enrollments",
    "student_ids_where",
]
