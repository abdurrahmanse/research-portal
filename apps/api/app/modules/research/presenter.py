"""Turns project rows into API shapes."""

import uuid
from collections import defaultdict
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure import public as academic
from app.modules.faculty import public as faculty
from app.modules.research.models import ResearchProject
from app.modules.research.repository import ResearchRepository
from app.modules.research.schemas import ProjectRow, StudentRef
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.modules.workflow import public as workflow


async def _members(
    db: AsyncSession, ids: Sequence[uuid.UUID]
) -> defaultdict[uuid.UUID, list[StudentRef]]:
    links = await ResearchRepository(db).members(ids)
    enrolled = await students.enrolled(db, [link.enrollment_id for link in links])
    members: defaultdict[uuid.UUID, list[StudentRef]] = defaultdict(list)
    for link in links:
        e = enrolled[link.enrollment_id]
        members[link.project_id].append(
            StudentRef(id=e.student_id, name=e.name, student_no=e.student_no)
        )
    return members


async def _lead_names(
    db: AsyncSession, ids: Sequence[uuid.UUID]
) -> dict[uuid.UUID, str]:
    """The current supervisor, or the last one when none is current."""
    assignments = await supervisors.history(db, ids)
    teacher = await faculty.faculty_names(db, [a.faculty_id for a in assignments])
    leads = [a for a in assignments if a.role == "SUPERVISOR"]
    final = {a.project_id: teacher[a.faculty_id] for a in leads}
    current = {a.project_id: teacher[a.faculty_id] for a in leads if a.ended_on is None}
    return final | current


async def project_rows(
    db: AsyncSession, projects: Sequence[ResearchProject]
) -> list[ProjectRow]:
    """Adds names to a page of projects with a fixed number of queries."""
    ids = [p.id for p in projects]
    members = await _members(db, ids)
    lead = await _lead_names(db, ids)
    programs = await academic.programs_by_id(db, [p.program_id for p in projects])
    departments = await academic.department_names(
        db, [p.department_id for p in projects]
    )
    progress: defaultdict[uuid.UUID, list[workflow.Stage]] = defaultdict(list)
    for stage in await workflow.stages(db, ids):
        progress[stage.project_id].append(stage)

    result = []
    for p in projects:
        stages = progress[p.id]
        current = next((s for s in stages if s.status != "APPROVED"), None)
        result.append(
            ProjectRow(
                id=p.id,
                code=p.code,
                title=p.title,
                status=p.status,
                source=p.source,
                verified=p.verified,
                level=programs[p.program_id].level,
                program=programs[p.program_id].code,
                department=departments[p.department_id],
                students=sorted(members[p.id], key=lambda s: s.student_no),
                supervisor=lead.get(p.id),
                current_stage=current.name if current else None,
                current_stage_status=current.status if current else None,
                stages_total=len(stages),
                stages_approved=sum(s.status == "APPROVED" for s in stages),
                started_on=p.started_on,
                completed_on=p.completed_on,
            )
        )
    return result
