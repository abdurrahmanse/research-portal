import secrets
import uuid
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.academic_structure import public as academic
from app.modules.authentication.public import Permission, Principal
from app.modules.certificates.models import IssuedDocument
from app.modules.faculty import public as faculty
from app.modules.research import public as research
from app.modules.students import public as students
from app.modules.supervisors import public as supervisors
from app.modules.workflow import public as workflow
from app.shared.db import conflict, forbidden

PREFIX = {
    "COMPLETION_CERTIFICATE": "CERT",
    "ENROLLMENT_LETTER": "LET",
    "SUPERVISOR_APPLICATION": "APP",
    "EXTENSION_APPLICATION": "APP",
}


async def issue(
    db: AsyncSession,
    user: Principal,
    project_id: uuid.UUID,
    student_id: uuid.UUID,
    kind: str,
) -> IssuedDocument:
    project = await research.require_view(db, user, project_id)
    if kind == "COMPLETION_CERTIFICATE":
        if Permission.CERTIFICATES_ISSUE not in user.permissions:
            raise forbidden()
        if project.status != "COMPLETED":
            raise conflict("The research is not completed.")
        if not project.verified:
            raise conflict("This historical record has not been verified.")
    elif (
        Permission.CERTIFICATES_ISSUE not in user.permissions
        and not await research.can_edit(db, user, project)
    ):
        raise forbidden()
    members = await students.enrolled(
        db, await research.enrollment_ids_of_project(db, project_id)
    )
    member = next((m for m in members.values() if m.student_id == student_id), None)
    if member is None:
        raise conflict("This student is not part of the project.")
    assignments = await supervisors.history(db, [project_id])
    lead = [a for a in assignments if a.role == "SUPERVISOR"]
    if not lead:
        raise conflict("The project has no supervisor on record.")
    teacher = await faculty.faculty_names(db, [lead[-1].faculty_id])
    programs = await academic.programs_by_id(db, [project.program_id])
    departments = await academic.department_names(db, [project.department_id])
    number = await db.scalar(select(func.count()).select_from(IssuedDocument))
    item = IssuedDocument(
        id=uuid.uuid4(),
        project_id=project_id,
        student_id=student_id,
        kind=kind,
        serial_no=f"{PREFIX[kind]}-{date.today().year}-{(number or 0) + 1:05d}",
        verify_code=secrets.token_urlsafe(24),
        snapshot={
            "student": member.name,
            "student_no": member.student_no,
            "title": project.title,
            "program": programs[project.program_id].name,
            "department": departments[project.department_id],
            "supervisor": teacher[lead[-1].faculty_id],
        },
        issued_by=user.name,
        issued_on=date.today(),
    )
    db.add(item)
    workflow.record_event(
        db,
        project_id,
        "document.issued",
        f"{item.serial_no} issued for {member.name}",
        user.name,
    )
    audit.record(
        db,
        "certificate.issued",
        actor_id=user.id,
        target_type="issued_document",
        target_id=str(item.id),
        details={"serial_no": item.serial_no},
    )
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise conflict(
            "A valid certificate already exists. Revoke it before reissuing."
        ) from error
    return item
