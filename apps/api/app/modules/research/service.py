import uuid
from collections import defaultdict
from collections.abc import Sequence
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Principal
from app.modules.documents import public as documents
from app.modules.faculty import public as faculty
from app.modules.research import public as access
from app.modules.research.models import (
    PROJECT_NUMBER,
    ProjectStudent,
    ResearchProject,
)
from app.modules.research.schemas import (
    EventOut,
    ProjectDetail,
    ProjectIn,
    ProjectRow,
    StageOut,
    StudentRef,
    SupervisorRef,
)
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.modules.workflow import public as workflow
from app.shared.db import conflict, forbidden, next_number


async def rows(
    db: AsyncSession, projects: Sequence[ResearchProject]
) -> list[ProjectRow]:
    """Adds names to a page of projects with a fixed number of queries."""
    ids = [p.id for p in projects]
    links = (
        await db.scalars(
            select(ProjectStudent).where(ProjectStudent.project_id.in_(ids))
        )
    ).all()
    enrolled = await students.enrolled(db, [link.enrollment_id for link in links])
    members: defaultdict[uuid.UUID, list[StudentRef]] = defaultdict(list)
    for link in links:
        e = enrolled[link.enrollment_id]
        members[link.project_id].append(
            StudentRef(id=e.student_id, name=e.name, student_no=e.student_no)
        )
    assignments = await supervisors.history(db, ids)
    teacher = await faculty.faculty_names(db, [a.faculty_id for a in assignments])
    lead = {
        a.project_id: teacher[a.faculty_id]
        for a in assignments
        if a.role == "SUPERVISOR" and a.ended_on is None
    }
    final_lead = {
        a.project_id: teacher[a.faculty_id]
        for a in assignments
        if a.role == "SUPERVISOR"
    }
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
                supervisor=lead.get(p.id) or final_lead.get(p.id),
                current_stage=current.name if current else None,
                current_stage_status=current.status if current else None,
                stages_total=len(stages),
                stages_approved=sum(s.status == "APPROVED" for s in stages),
                started_on=p.started_on,
                completed_on=p.completed_on,
            )
        )
    return result


async def detail(
    db: AsyncSession, user: Principal, project_id: uuid.UUID
) -> ProjectDetail:
    project = await access.require_view(db, user, project_id)
    row = (await rows(db, [project]))[0]
    assignments = await supervisors.history(db, [project.id])
    names = await faculty.faculty_names(db, [a.faculty_id for a in assignments])
    authority = await access.decision_authority(db, user, project)
    return ProjectDetail(
        **row.model_dump(),
        abstract=project.abstract,
        supervision=[
            SupervisorRef(
                faculty_id=a.faculty_id,
                name=names[a.faculty_id],
                role=a.role,
                started_on=a.started_on,
                ended_on=a.ended_on,
            )
            for a in assignments
        ],
        stages=[
            StageOut.model_validate(s, from_attributes=True)
            for s in await workflow.stages(db, [project.id])
        ],
        timeline=[
            EventOut.model_validate(e, from_attributes=True)
            for e in await workflow.timeline(db, [project.id])
        ],
        can_edit=await access.can_edit(db, user, project),
        can_manage=await access.manages_department(db, user, project.department_id),
        can_decide=authority.can_decide,
        decides_for_department=authority.departmental and not authority.conflicted,
        decision_committees=(
            [] if authority.conflicted else list(authority.committees)
        ),
    )


async def create(db: AsyncSession, user: Principal, body: ProjectIn) -> uuid.UUID:
    program = await academic.require_program(db, body.program_id)
    if not await access.manages_department(db, user, program.department_id):
        raise forbidden()
    found = await students.enrolled(db, body.enrollment_ids)
    if len(found) != len(set(body.enrollment_ids)) or any(
        e.program_id != program.id for e in found.values()
    ):
        raise conflict("Every student must be enrolled in the selected program.")
    await faculty.require_faculty(db, body.supervisor_id)
    template = await workflow.active_template(db, program.level)
    number = await next_number(db, PROJECT_NUMBER)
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
    workflow.record_event(
        db, project.id, "project.created", "Research project registered", user.name
    )
    audit.record(
        db,
        "project.created",
        actor_id=user.id,
        target_type="project",
        target_id=str(project.id),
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
    await access.require_manage(db, user, project_id)
    teacher = await faculty.require_faculty(db, faculty_id)
    current = await supervisors.history(db, [project_id])
    if any(a.faculty_id == faculty_id and a.ended_on is None for a in current):
        raise conflict("This teacher already supervises the project.")
    if role == "SUPERVISOR":
        await supervisors.end_active(db, project_id, "SUPERVISOR")
    db.add(supervisors.new_assignment(project_id, faculty_id, role, date.today()))
    label = role.replace("_", "-").lower()
    workflow.record_event(
        db,
        project_id,
        "supervision.assigned",
        f"{teacher.name} assigned as {label}",
        user.name,
    )
    audit.record(
        db,
        "supervision.assigned",
        actor_id=user.id,
        target_type="project",
        target_id=str(project_id),
        details={"faculty_id": str(faculty_id), "role": role},
    )
    await db.commit()


async def reopen_stage(
    db: AsyncSession,
    user: Principal,
    project_id: uuid.UUID,
    stage_id: uuid.UUID,
    reason: str,
) -> None:
    project = await access.require_manage(db, user, project_id)
    if await access.is_supervised_by(db, user, project_id):
        raise forbidden()
    if project.status != "ACTIVE":
        raise conflict("Only an active project can be reopened at a stage.")
    if not any(s.id == stage_id for s in await workflow.stages(db, [project_id])):
        raise conflict("That stage does not belong to this project.")
    stage, _ = await workflow.apply(db, stage_id, "reopen", user.name)
    workflow.record_event(
        db,
        project_id,
        "stage.reopened",
        f"{stage.name} reopened after rejection: {reason}",
        user.name,
    )
    audit.record(
        db,
        "stage.reopened",
        actor_id=user.id,
        target_type="project",
        target_id=str(project_id),
        details={"stage": stage.name, "reason": reason},
    )
    await db.commit()


async def submit_stage(
    db: AsyncSession, user: Principal, project_id: uuid.UUID, stage_id: uuid.UUID
) -> None:
    project = await access.require_edit(db, user, project_id)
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
