"""Publications and completion certificates."""

import secrets
from datetime import timedelta

from app.modules.certificates.models import IssuedDocument
from app.modules.publications.models import Publication
from app.seed.builder import SeedBuilder, at
from app.seed.data.academics import DEPARTMENTS
from app.seed.projects.case import Case

VENUES = [
    "Journal of Applied Research (demo)",
    "International Conference on Applied Science (demo)",
    "Regional Studies Review (demo)",
]


def add_publication(builder: SeedBuilder, case: Case) -> None:
    plan, project = case.plan, case.project
    completed = plan.status == "COMPLETED"
    expected = (completed and plan.number % 2 == 0) or (
        plan.program.level in ("PHD", "MPHIL") and case.done >= 4
    )
    if not expected:
        return
    published = completed and plan.number % 4 == 0
    names = [student.name for student, _ in case.members]
    completed_on = project.completed_on
    # The order of the random choices below is part of the repeatable data.
    venue = builder.rng.choice(VENUES)
    venue_type = builder.rng.choice(["JOURNAL", "CONFERENCE"])
    status = (
        "PUBLISHED"
        if published
        else builder.rng.choice(["SUBMITTED", "UNDER_REVIEW", "ACCEPTED"])
    )
    builder.add(
        Publication(
            project_id=project.id,
            title=project.title,
            authors=", ".join([*names, case.lead.name]),
            venue=venue,
            venue_type=venue_type,
            status=status,
            doi=f"10.0000/demo.{plan.year}.{plan.number + 1}" if published else None,
            published_on=min(completed_on + timedelta(days=90), builder.today)
            if published and completed_on
            else None,
            created_at=at(completed_on or project.started_on + timedelta(days=100)),
        )
    )


def add_certificates(builder: SeedBuilder, case: Case) -> None:
    plan, project = case.plan, case.project
    if not (plan.status == "COMPLETED" and plan.verified and plan.number % 3 != 2):
        return
    completed_on = project.completed_on
    issued = (
        min(completed_on + timedelta(days=20), builder.today)
        if completed_on
        else builder.today
    )
    for student, enrollment in case.members:
        serial = builder.counts.get("IssuedDocument", 0) + 1
        builder.add(
            IssuedDocument(
                project_id=project.id,
                student_id=student.id,
                kind="COMPLETION_CERTIFICATE",
                serial_no=f"CERT-{issued.year}-{serial:05d}",
                verify_code=secrets.token_urlsafe(24),
                snapshot={
                    "student": student.name,
                    "student_no": enrollment.student_no,
                    "title": project.title,
                    "program": plan.program.name,
                    "department": DEPARTMENTS[case.department_code],
                    "supervisor": case.lead.name,
                },
                status="ISSUED",
                issued_by="Mr. Delwar Hossain",
                issued_on=issued,
                created_at=at(issued),
            )
        )
