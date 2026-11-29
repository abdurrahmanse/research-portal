"""All research queries, including the SELECTs other queries build on."""

import uuid
from collections.abc import Iterable, Sequence
from typing import Any

from sqlalchemy import Select, func, or_, select

from app.modules.research.models import (
    PROJECT_NUMBER,
    ProjectStudent,
    ResearchProject,
)
from app.modules.students import public as students
from app.shared.db import get_or_404, next_number, paginate
from app.shared.repository import BaseRepository


def project_ids() -> Select[uuid.UUID]:
    return select(ResearchProject.id)


def project_ids_with_enrollments(enrollments: Select[Any]) -> Select[uuid.UUID]:
    return select(ProjectStudent.project_id).where(
        ProjectStudent.enrollment_id.in_(enrollments)
    )


def enrollment_ids_in(projects: Select[uuid.UUID]) -> Select[uuid.UUID]:
    return select(ProjectStudent.enrollment_id).where(
        ProjectStudent.project_id.in_(projects)
    )


class ResearchRepository(BaseRepository):
    async def get(self, project_id: uuid.UUID) -> ResearchProject:
        return await get_or_404(self.db, ResearchProject, project_id)

    async def find_in_scope(
        self, project_id: uuid.UUID, scope: Select[uuid.UUID]
    ) -> ResearchProject | None:
        query = select(ResearchProject).where(
            ResearchProject.id == project_id, ResearchProject.id.in_(scope)
        )
        return await self.db.scalar(query)

    async def by_ids(self, ids: Iterable[uuid.UUID]) -> Sequence[ResearchProject]:
        query = select(ResearchProject).where(ResearchProject.id.in_(set(ids)))
        return (await self.db.scalars(query)).all()

    async def page(
        self,
        scope: Select[uuid.UUID],
        *,
        status: str | None,
        of_student: Select[uuid.UUID] | None,
        term: str | None,
        cursor: str | None,
        limit: int,
    ) -> tuple[list[ResearchProject], str | None]:
        query = select(ResearchProject).where(ResearchProject.id.in_(scope))
        if status:
            query = query.where(ResearchProject.status == status)
        if of_student is not None:
            query = query.where(ResearchProject.id.in_(of_student))
        if term:
            by_student = project_ids_with_enrollments(
                students.matching_enrollment_ids(term)
            )
            query = query.where(
                or_(
                    ResearchProject.title.icontains(term, autoescape=True),
                    ResearchProject.code.icontains(term, autoescape=True),
                    ResearchProject.id.in_(by_student),
                )
            )
        return await paginate(self.db, query, ResearchProject, cursor, limit)

    async def record_page(
        self,
        model: Any,
        scope: Select[uuid.UUID],
        *,
        project_id: uuid.UUID | None,
        of_student: Select[uuid.UUID] | None,
        cursor: str | None,
        limit: int,
        where: Iterable[Any] = (),
    ) -> tuple[list[Any], str | None]:
        """A page of any table that has a `project_id` column."""
        query = select(model).where(model.project_id.in_(scope), *where)
        if project_id:
            query = query.where(model.project_id == project_id)
        if of_student is not None:
            query = query.where(model.project_id.in_(of_student))
        return await paginate(self.db, query, model, cursor, limit)

    async def search(
        self, scope: Select[uuid.UUID], term: str, limit: int
    ) -> Sequence[ResearchProject]:
        query = (
            select(ResearchProject)
            .where(
                ResearchProject.id.in_(scope),
                or_(
                    ResearchProject.title.icontains(term, autoescape=True),
                    ResearchProject.code.icontains(term, autoescape=True),
                    ResearchProject.abstract.icontains(term, autoescape=True),
                ),
            )
            .order_by(ResearchProject.code)
            .limit(limit)
        )
        return (await self.db.scalars(query)).all()

    async def count_by(self, column: Any, scope: Select[uuid.UUID]) -> dict[Any, int]:
        """Counts of the projects in scope, grouped by one column or expression."""
        rows = await self.db.execute(
            select(column, func.count())
            .where(ResearchProject.id.in_(scope))
            .group_by(column)
            .order_by(column)
        )
        return {key: total for key, total in rows}

    async def members(self, ids: Sequence[uuid.UUID]) -> Sequence[ProjectStudent]:
        query = select(ProjectStudent).where(ProjectStudent.project_id.in_(ids))
        return (await self.db.scalars(query)).all()

    async def enrollment_ids(self, project_id: uuid.UUID) -> list[uuid.UUID]:
        query = select(ProjectStudent.enrollment_id).where(
            ProjectStudent.project_id == project_id
        )
        return list(await self.db.scalars(query))

    async def next_code_number(self) -> int:
        return await next_number(self.db, PROJECT_NUMBER)
