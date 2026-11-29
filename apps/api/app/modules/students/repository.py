import uuid
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from sqlalchemy import Select, func, or_, select

from app.modules.students.models import Enrollment, Student
from app.shared.db import get_or_404, paginate
from app.shared.repository import BaseRepository


@dataclass(frozen=True, slots=True)
class EnrolledStudent:
    enrollment_id: uuid.UUID
    student_id: uuid.UUID
    name: str
    student_no: str
    program_id: uuid.UUID
    session_id: uuid.UUID
    status: str


# Subqueries other modules may embed in their own queries.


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


def enrollment_ids_of(student_id: uuid.UUID) -> Select[uuid.UUID]:
    return select(Enrollment.id).where(Enrollment.student_id == student_id)


def student_ids_where(
    *, enrollment_ids: Select[uuid.UUID], program_ids: Select[uuid.UUID] | None
) -> Select[uuid.UUID]:
    """Students with a listed enrollment, or enrolled in a listed program."""
    rules = [Enrollment.id.in_(enrollment_ids)]
    if program_ids is not None:
        rules.append(Enrollment.program_id.in_(program_ids))
    return select(Enrollment.student_id).where(or_(*rules))


class StudentRepository(BaseRepository):
    async def page(
        self,
        *,
        within: Select[uuid.UUID] | None,
        term: str | None,
        program_id: uuid.UUID | None,
        cursor: str | None,
        limit: int,
    ) -> tuple[list[Student], str | None]:
        query = select(Student)
        if within is not None:
            query = query.where(Student.id.in_(within))
        if term:
            by_number = select(Enrollment.student_id).where(
                Enrollment.student_no.istartswith(term, autoescape=True)
            )
            query = query.where(
                or_(
                    Student.name.icontains(term, autoescape=True),
                    Student.id.in_(by_number),
                )
            )
        if program_id:
            query = query.where(
                Student.id.in_(
                    select(Enrollment.student_id).where(
                        Enrollment.program_id == program_id
                    )
                )
            )
        return await paginate(self.db, query, Student, cursor, limit)

    async def find_visible(
        self, student_id: uuid.UUID, within: Select[uuid.UUID] | None
    ) -> Student:
        """The same 404 for a hidden and a missing record."""
        query = select(Student).where(Student.id == student_id)
        if within is not None:
            query = query.where(Student.id.in_(within))
        student = await self.db.scalar(query)
        if student is None:
            return await get_or_404(self.db, Student, uuid.UUID(int=0))
        return student

    async def enrollments_of(
        self, student_ids: Sequence[uuid.UUID]
    ) -> Sequence[Enrollment]:
        query = (
            select(Enrollment)
            .where(Enrollment.student_id.in_(student_ids))
            .order_by(Enrollment.created_at)
        )
        return (await self.db.scalars(query)).all()

    async def enrolled(
        self, enrollment_ids: Iterable[uuid.UUID]
    ) -> dict[uuid.UUID, EnrolledStudent]:
        rows = await self.db.execute(
            select(Enrollment, Student.name)
            .join(Student, Student.id == Enrollment.student_id)
            .where(Enrollment.id.in_(set(enrollment_ids)))
        )
        return {
            e.id: EnrolledStudent(
                e.id,
                e.student_id,
                name,
                e.student_no,
                e.program_id,
                e.session_id,
                e.status,
            )
            for e, name in rows
        }

    async def search_ids(
        self, term: str, within: Select[uuid.UUID] | None, limit: int
    ) -> list[uuid.UUID]:
        query = matching_enrollment_ids(term)
        if within is not None:
            query = query.where(Enrollment.student_id.in_(within))
        ordered = query.order_by(Enrollment.student_no).limit(limit)
        return list(await self.db.scalars(ordered))

    async def count_people(self, enrollment_ids: Select[uuid.UUID]) -> int:
        """People, not enrollments."""
        query = select(func.count(func.distinct(Enrollment.student_id))).where(
            Enrollment.id.in_(enrollment_ids)
        )
        return await self.db.scalar(query) or 0
