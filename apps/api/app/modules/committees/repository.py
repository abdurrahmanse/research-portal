import uuid
from collections.abc import Iterable, Sequence

from sqlalchemy import Select, func, select

from app.modules.committees.models import Committee, CommitteeMember, ProjectCommittee
from app.shared.db import get_or_404
from app.shared.repository import BaseRepository


def mandated_project_ids(faculty_id: uuid.UUID) -> Select[uuid.UUID]:
    """Projects assigned to a committee on which the teacher currently sits."""
    return (
        select(ProjectCommittee.project_id)
        .join(
            CommitteeMember,
            CommitteeMember.committee_id == ProjectCommittee.committee_id,
        )
        .where(
            CommitteeMember.faculty_id == faculty_id,
            CommitteeMember.ended_on.is_(None),
        )
    )


class CommitteeRepository(BaseRepository):
    async def get(self, committee_id: uuid.UUID) -> Committee:
        return await get_or_404(self.db, Committee, committee_id)

    async def all(self) -> Sequence[Committee]:
        return (await self.db.scalars(select(Committee).order_by(Committee.name))).all()

    async def all_members(self) -> Sequence[CommitteeMember]:
        query = select(CommitteeMember).order_by(CommitteeMember.role)
        return (await self.db.scalars(query)).all()

    async def project_counts(self) -> dict[uuid.UUID, int]:
        rows = await self.db.execute(
            select(ProjectCommittee.committee_id, func.count()).group_by(
                ProjectCommittee.committee_id
            )
        )
        return {committee_id: total for committee_id, total in rows}

    async def by_ids(self, ids: Iterable[uuid.UUID]) -> dict[uuid.UUID, Committee]:
        query = select(Committee).where(Committee.id.in_(set(ids)))
        return {row.id: row for row in await self.db.scalars(query)}

    async def current_members(
        self, committee_id: uuid.UUID
    ) -> Sequence[CommitteeMember]:
        query = select(CommitteeMember).where(
            CommitteeMember.committee_id == committee_id,
            CommitteeMember.ended_on.is_(None),
        )
        return (await self.db.scalars(query)).all()

    async def of_project(self, project_id: uuid.UUID) -> list[uuid.UUID]:
        query = select(ProjectCommittee.committee_id).where(
            ProjectCommittee.project_id == project_id
        )
        return list(await self.db.scalars(query))

    async def chaired_for(
        self, faculty_id: uuid.UUID, project_id: uuid.UUID
    ) -> list[uuid.UUID]:
        query = (
            select(CommitteeMember.committee_id)
            .join(
                ProjectCommittee,
                ProjectCommittee.committee_id == CommitteeMember.committee_id,
            )
            .where(
                CommitteeMember.faculty_id == faculty_id,
                CommitteeMember.role == "CHAIR",
                CommitteeMember.ended_on.is_(None),
                ProjectCommittee.project_id == project_id,
            )
            .order_by(CommitteeMember.committee_id)
        )
        return list(await self.db.scalars(query))
