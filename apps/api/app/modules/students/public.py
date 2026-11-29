"""What other modules may use."""

import uuid
from collections.abc import Iterable

from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.students.repository import (
    EnrolledStudent,
    StudentRepository,
    enrollment_ids_of,
    matching_enrollment_ids,
    student_ids_where,
)


async def enrolled(
    db: AsyncSession, enrollment_ids: Iterable[uuid.UUID]
) -> dict[uuid.UUID, EnrolledStudent]:
    return await StudentRepository(db).enrolled(enrollment_ids)


async def count_students(db: AsyncSession, enrollment_ids: Select[uuid.UUID]) -> int:
    return await StudentRepository(db).count_people(enrollment_ids)


async def search(
    db: AsyncSession, term: str, within: Select[uuid.UUID] | None, limit: int
) -> list[EnrolledStudent]:
    """By student ID prefix or name. `within` limits the student ids."""
    repo = StudentRepository(db)
    found = await repo.enrolled(await repo.search_ids(term, within, limit))
    return sorted(found.values(), key=lambda item: item.student_no)


__all__ = [
    "EnrolledStudent",
    "count_students",
    "enrolled",
    "enrollment_ids_of",
    "matching_enrollment_ids",
    "search",
    "student_ids_where",
]
