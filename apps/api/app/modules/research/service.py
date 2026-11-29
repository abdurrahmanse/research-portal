"""Registering research, assigning supervisors and moving a project."""

import uuid
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Principal
from app.modules.documents import public as documents
from app.modules.faculty import public as faculty
from app.modules.research import policy
from app.modules.research.activity import record_change
from app.modules.research.models import ProjectStudent, ResearchProject
from app.modules.research.repository import ResearchRepository
from app.modules.research.schemas import ProjectIn
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.modules.workflow import public as workflow
from app.shared.db import conflict, forbidden


async def _require_enrolled(
    db: AsyncSession, enrollment_ids: list[uuid.UUID], program_id: uuid.UUID
) -> None:
    found = await students.enrolled(db, enrollment_ids)
    if len(found) != len(set(enrollment_ids)) or any(
        e.program_id != program_id for e in found.values()
    ):
        raise conflict("Every student must be enrolled in the selected program.")


async def create(db: AsyncSession, user: Principal, body: ProjectIn) -> uuid.UUID:
    program = await academic.require_program(db, body.program_id)
    if not await policy.manages_department(db, user, program.department_id):
        raise forbidden()
    await _require_enrolled(db, body.enrollment_ids, program.id)
    await faculty.require_faculty(db, body.supervisor_id)
    template = await workflow.active_template(db, program.level)
    number = await ResearchRepository(db).next_code_number()
    project = ResearchProject(
        id=uuid.uuid4(),
        code=f"RP-{date.today().year}-{number:04d}",
        title=body.title,
        abstract=body.abstract,
        department_id=program.department_id,
        program_id=program.id,
        template_id=template.id,
        started_on=date.today(),
    )
    db.add(project)
    await db.flush()
    for enrollment_id in set(body.enrollment_ids):
        db.add(ProjectStudent(project_id=project.id, enrollment_id=enrollment_id))
    db.add(
        supervisors.new_assignment(
            project.id, body.supervisor_id, "SUPERVISOR", date.today()
        )
    )
    await workflow.start(db, project.id, template.id)
    record_change(
        db,
        user,
        project.id,
        "project.created",
        "Research project registered",
        target_type="project",
        target_id=project.id,
    )
    await db.commit()
    return project.id


async def assign_supervisor(
    db: AsyncSession,
    user: Principal,
    project_id: uuid.UUID,
    faculty_id: uuid.UUID,
    role: str,
) -> None:
    await policy.require_manage(db, user, project_id)
    teacher = await faculty.require_faculty(db, faculty_id)
    current = await supervisors.history(db, [project_id])
    if any(a.faculty_id == faculty_id and a.ended_on is None for a in current):
        raise conflict("This teacher already supervises the project.")
    if role == "SUPERVISOR":
        await supervisors.end_active(db, project_id, "SUPERVISOR")
    db.add(supervisors.new_assignment(project_id, faculty_id, role, date.today()))
    label = role.replace("_", "-").lower()
    record_change(
        db,
        user,
        project_id,
        "supervision.assigned",
        f"{teacher.name} assigned as {label}",
        target_type="project",
        target_id=project_id,
        details={"faculty_id": str(faculty_id), "role": role},
    )
    await db.commit()


async def change_status(
    db: AsyncSession,
    user: Principal,
    project_id: uuid.UUID,
    status: str,
    reason: str,
) -> None:
    project = await policy.require_manage(db, user, project_id)
    if project.status == "COMPLETED":
        raise conflict("A completed project cannot be reopened here.")
    project.status = status
    # The timeline and the audit log name this change differently.
    workflow.record_event(
        db,
        project_id,
        "project.status",
        f"Status changed to {status.replace('_', ' ').lower()}: {reason}",
        user.name,
    )
    audit.record(
        db,
        "project.status_changed",
        actor_id=user.id,
        target_type="project",
        target_id=str(project_id),
        details={"status": status},
    )
    await db.commit()


async def reopen_stage(
    db: AsyncSession,
    user: Principal,
    project_id: uuid.UUID,
    stage_id: uuid.UUID,
    reason: str,
) -> None:
    project = await policy.require_manage(db, user, project_id)
    if await policy.is_supervised_by(db, user, project_id):
        raise forbidden()
    if project.status != "ACTIVE":
        raise conflict("Only an active project can be reopened at a stage.")
    if not any(s.id == stage_id for s in await workflow.stages(db, [project_id])):
        raise conflict("That stage does not belong to this project.")
    stage, _ = await workflow.apply(db, stage_id, "reopen", user.name)
    record_change(
        db,
        user,
        project_id,
        "stage.reopened",
        f"{stage.name} reopened after rejection: {reason}",
        target_type="project",
        target_id=project_id,
        details={"stage": stage.name, "reason": reason},
    )
    await db.commit()


async def submit_stage(
    db: AsyncSession, user: Principal, project_id: uuid.UUID, stage_id: uuid.UUID
) -> None:
    project = await policy.require_edit(db, user, project_id)
    if project.status != "ACTIVE":
        raise conflict("Only an active project can move forward.")
    stage = next(
        (s for s in await workflow.stages(db, [project_id]) if s.id == stage_id), None
    )
    if stage is None:
        raise conflict("That stage does not belong to this project.")
    needed = stage.required_document
    if needed and not await documents.has_kind(db, project_id, needed):
        kind = needed.replace("_", " ").lower()
        raise conflict(f"Upload the required {kind} document first.")
    await workflow.apply(db, stage_id, "submit", user.name)
    await db.commit()
