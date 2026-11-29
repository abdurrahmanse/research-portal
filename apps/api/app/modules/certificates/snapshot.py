"""The facts a document certifies, collected at the moment of issue."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.academic_structure import public as academic
from app.modules.faculty import public as faculty
from app.modules.research import public as research
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.shared.db import conflict


async def _member(
    db: AsyncSession, project_id: uuid.UUID, student_id: uuid.UUID
) -> students.EnrolledStudent:
    members = await students.enrolled(
        db, await research.enrollment_ids_of_project(db, project_id)
    )
    member = next((m for m in members.values() if m.student_id == student_id), None)
    if member is None:
        raise conflict("This student is not part of the project.")
    return member


async def _supervisor_name(db: AsyncSession, project_id: uuid.UUID) -> str:
    assignments = await supervisors.history(db, [project_id])
    lead = [a for a in assignments if a.role == "SUPERVISOR"]
    if not lead:
        raise conflict("The project has no supervisor on record.")
    names = await faculty.faculty_names(db, [lead[-1].faculty_id])
    return names[lead[-1].faculty_id]


async def take(
    db: AsyncSession,
    project: research.ResearchProject,
    student_id: uuid.UUID,
) -> dict[str, str]:
    member = await _member(db, project.id, student_id)
    supervisor = await _supervisor_name(db, project.id)
    programs = await academic.programs_by_id(db, [project.program_id])
    departments = await academic.department_names(db, [project.department_id])
    return {
        "student": member.name,
        "student_no": member.student_no,
        "title": project.title,
        "program": programs[project.program_id].name,
        "department": departments[project.department_id],
        "supervisor": supervisor,
    }
