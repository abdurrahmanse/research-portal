"""Students, supervisors and committee mandates of a project."""

from datetime import timedelta

from app.modules.committees.models import ProjectCommittee
from app.modules.faculty.models import FacultyProfile
from app.modules.research.models import ProjectStudent
from app.modules.students.models import Enrollment, Student
from app.modules.supervisors.models import SupervisionAssignment
from app.seed.builder import SeedBuilder, at
from app.seed.data.accounts import DEMO_DOMAIN
from app.seed.projects.case import Case, add_event
from app.seed.world import World


async def add_students(builder: SeedBuilder, world: World, case: Case) -> None:
    plan, project = case.plan, case.project
    team = builder.rng.choice([1, 2, 3]) if plan.program.level == "BACHELOR" else 1
    for _ in range(team):
        builder.student_serial += 1
        serial = builder.student_serial
        name = builder.person()
        student = builder.add(
            Student(
                name=name,
                email=f"student{serial:03d}@{DEMO_DOMAIN}",
                phone=None,
                created_at=at(project.started_on) + timedelta(seconds=serial),
            )
        )
        await builder.db.flush()
        enrollment = builder.add(
            Enrollment(
                student_id=student.id,
                program_id=plan.program.id,
                session_id=world.reference.sessions[plan.year].id,
                student_no=f"{plan.year % 100}{case.department_code}{serial:04d}",
                status="GRADUATED" if plan.status == "COMPLETED" else "ENROLLED",
            )
        )
        await builder.db.flush()
        builder.add(ProjectStudent(project_id=project.id, enrollment_id=enrollment.id))
        case.members.append((student, enrollment))


def _assign(
    builder: SeedBuilder,
    case: Case,
    teacher: FacultyProfile,
    role: str = "SUPERVISOR",
    **dates: object,
) -> None:
    values = {
        "started_on": case.project.started_on,
        "ended_on": case.project.completed_on,
    } | dates
    builder.add(
        SupervisionAssignment(
            project_id=case.project.id, faculty_id=teacher.id, role=role, **values
        )
    )


def add_supervision(builder: SeedBuilder, world: World, case: Case) -> None:
    pool = list(world.people.faculty[case.department_code])
    case.lead = case.plan.supervisor or builder.rng.choice(pool)
    others = [f for f in pool if f.id != case.lead.id]
    if case.plan.number % 11 == 5:  # a reassignment, kept as history
        former = others.pop()
        changed = case.day_after(1)
        _assign(builder, case, former, ended_on=changed)
        _assign(builder, case, case.lead, started_on=changed)
        add_event(
            builder,
            case.project,
            "supervision.assigned",
            f"Supervisor changed from {former.name} to {case.lead.name}",
            changed,
        )
    else:
        _assign(builder, case, case.lead)
    if case.plan.number % 3 == 0:
        _assign(builder, case, builder.rng.choice(others), "CO_SUPERVISOR")


def add_mandates(builder: SeedBuilder, case: Case) -> None:
    for committee, _ in case.boards.values():
        builder.add(
            ProjectCommittee(project_id=case.project.id, committee_id=committee.id)
        )
