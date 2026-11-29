"""Fills the LOCAL DEVELOPMENT database with fictitious demo data.

    pnpm db:seed             add the demo data to an empty research database
    pnpm db:seed -- --reset  remove research data and demo accounts first

All people, students and research here are invented. Sign-in accounts that are
not demo accounts are never changed or removed.
"""

import argparse
import asyncio
import os
import random
import secrets
import sys
import uuid
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any

from reportlab.pdfgen import canvas
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Settings, get_settings
from app.core.security import hash_password
from app.modules import audit
from app.modules.academic_structure.models import AcademicSession, Department, Program
from app.modules.authentication.models import AccountStatus, Role, RoleAssignment, User
from app.modules.certificates.models import IssuedDocument
from app.modules.committees.models import Committee, CommitteeMember, ProjectCommittee
from app.modules.documents import public as documents
from app.modules.faculty.models import FacultyProfile
from app.modules.presentations.models import Presentation
from app.modules.progress.models import ProgressReport
from app.modules.proposals.models import Proposal
from app.modules.publications.models import Publication
from app.modules.research.models import ProjectStudent, ResearchProject
from app.modules.reviews.models import Decision
from app.modules.students.models import Enrollment, Student
from app.modules.supervisors.models import SupervisionAssignment
from app.modules.thesis.models import Thesis
from app.modules.workflow.models import (
    CaseEvent,
    StageDefinition,
    StageInstance,
    WorkflowTemplate,
)

DEMO_DOMAIN = "demo.example.edu"
RESEARCH_TABLES = (
    "departments, workflow_templates, students, faculty_profiles, committees, "
    "research_projects, case_events"
)
# Starts the number sequences after the highest number already in use.
SYNC_SEQUENCES = """
SELECT setval('research_project_number', GREATEST(1, COALESCE(
         (SELECT max(right(code, 4)::int) FROM research_projects), 0))),
       setval('issued_document_number', GREATEST(1, COALESCE(
         (SELECT max(right(serial_no, 5)::int) FROM issued_documents), 0)))
"""
DEPARTMENTS = {
    "CSE": "Computer Science and Engineering",
    "EEE": "Electrical and Electronic Engineering",
    "BBA": "Business Administration",
    "ENV": "Environmental Science",
}
PROGRAMS = [
    ("CSE", "BSC-CSE", "BSc in Computer Science and Engineering", "BACHELOR"),
    ("CSE", "MSC-CSE", "MSc in Computer Science and Engineering", "MASTER"),
    ("CSE", "PHD-CSE", "PhD in Computer Science and Engineering", "PHD"),
    ("EEE", "BSC-EEE", "BSc in Electrical and Electronic Engineering", "BACHELOR"),
    ("EEE", "MSC-EEE", "MSc in Electrical and Electronic Engineering", "MASTER"),
    ("BBA", "BBA", "Bachelor of Business Administration", "BACHELOR"),
    ("BBA", "MBA", "Master of Business Administration", "MASTER"),
    ("ENV", "MSC-ENV", "MSc in Environmental Science", "MASTER"),
    ("ENV", "MPHIL-ENV", "MPhil in Environmental Science", "MPHIL"),
]
# (stage name, stage type, required document). Sample stages: the real ACPC and
# RAC sequence must be confirmed with the university.
_START = [
    ("Proposal submission", "SUBMISSION", "PROPOSAL"),
    ("Proposal presentation", "PRESENTATION", None),
]
_END = [
    ("Thesis submission", "SUBMISSION", "THESIS"),
    ("Final defense", "EVALUATION", None),
    ("Final approval", "APPROVAL", None),
]
TEMPLATES = {
    "BACHELOR": [*_START, ("ACPC review", "COMMITTEE_REVIEW", None), *_END],
    "MASTER": [
        *_START,
        ("ACPC review", "COMMITTEE_REVIEW", None),
        ("RAC approval", "COMMITTEE_REVIEW", None),
        ("Research progress", "PROGRESS", "PROGRESS_REPORT"),
        ("Pre-defense presentation", "PRESENTATION", None),
        *_END,
    ],
}
TEMPLATES["MPHIL"] = TEMPLATES["PHD"] = [
    *TEMPLATES["MASTER"][:5],
    ("Annual research seminar", "PRESENTATION", None),
    *TEMPLATES["MASTER"][5:],
]
FIRST = [
    "Arif",
    "Nusrat",
    "Tanvir",
    "Farhana",
    "Imran",
    "Sadia",
    "Rakib",
    "Mehzabin",
    "Shahriar",
    "Tasnim",
    "Fahim",
    "Jannat",
    "Nayeem",
    "Sumaiya",
    "Rafiq",
    "Ayesha",
    "Mahmud",
    "Lamia",
    "Sabbir",
    "Maliha",
    "Hasib",
    "Rumana",
]
LAST = [
    "Rahman",
    "Akter",
    "Hossain",
    "Sultana",
    "Ahmed",
    "Khatun",
    "Islam",
    "Chowdhury",
    "Karim",
    "Haque",
    "Uddin",
    "Jahan",
    "Alam",
    "Siddique",
    "Mia",
    "Sarker",
]
TOPICS = {
    "CSE": [
        "Deep learning for early detection of crop diseases from leaf images",
        "A privacy preserving federated model for hospital records",
        "Low resource speech recognition for classroom lectures",
        "Graph based detection of fraudulent mobile transactions",
        "Energy aware task scheduling in edge computing clusters",
        "Explainable intrusion detection for campus networks",
        "Automatic assessment of short answers using language models",
        "Traffic flow forecasting from sparse roadside sensors",
    ],
    "EEE": [
        "Maximum power point tracking under partial shading",
        "Fault location in rural distribution feeders",
        "A low cost smart meter with tamper detection",
        "Antenna design for compact wearable devices",
        "Battery health estimation for electric three wheelers",
        "Voltage stability of grids with high solar penetration",
    ],
    "BBA": [
        "Mobile financial services and household saving behaviour",
        "Supply chain resilience in small garment suppliers",
        "Employee retention practices in private universities",
        "Consumer trust in online grocery platforms",
        "Working capital management of listed pharmaceutical firms",
    ],
    "ENV": [
        "Seasonal variation of heavy metals in urban canals",
        "Community adaptation to riverbank erosion",
        "Microplastic abundance in municipal compost",
        "Air quality and school attendance near brick kilns",
        "Wetland loss measured from two decades of satellite images",
    ],
}
DEMO_ACCOUNTS = [
    ("research.admin", "Dr. Selina Parveen", Role.RESEARCH_ADMINISTRATOR, "ENV"),
    ("coordinator.cse", "Dr. Kamrul Hasan", Role.DEPARTMENT_COORDINATOR, "CSE"),
    ("faculty.cse", "Dr. Nadia Karim", Role.FACULTY, "CSE"),
    ("chair.cse", "Prof. Anisur Rahman", Role.FACULTY, "CSE"),
    ("office", "Mr. Delwar Hossain", Role.RESEARCH_OFFICE_STAFF, "BBA"),
]
DESIGNATIONS = ["Professor", "Associate Professor", "Assistant Professor", "Lecturer"]


def ensure_local(settings: Settings) -> None:
    local = any(
        h in settings.database_url for h in ("@localhost", "@127.0.0.1", "//localhost")
    )
    if settings.is_production or not local:
        sys.exit("Refusing: demo data is only for a local development database.")


def at(day: date, hour: int = 10) -> datetime:
    return datetime.combine(day, time(hour), tzinfo=UTC)


def demo_pdf(path: Path, title: str, subtitle: str) -> bytes:
    page = canvas.Canvas(str(path))
    page.setFont("Times-Bold", 14)
    page.drawString(60, 780, "DEMO DOCUMENT (fictitious content)")
    page.setFont("Times-Roman", 12)
    page.drawString(60, 750, subtitle)
    page.drawString(60, 730, title[:90])
    page.save()
    return path.read_bytes()


async def reset(db: AsyncSession) -> None:
    """Removes research data and demo accounts. Real accounts and audit stay."""
    # Needs table ownership: the append-only trigger is paused for this reset.
    await db.execute(text("ALTER TABLE case_events DISABLE TRIGGER USER"))
    await db.execute(text(f"TRUNCATE {RESEARCH_TABLES} CASCADE"))
    await db.execute(text("ALTER TABLE case_events ENABLE TRIGGER USER"))
    demo = f"%@{DEMO_DOMAIN}"
    for table in ("role_assignments", "user_sessions", "trusted_devices"):
        await db.execute(
            text(
                f"DELETE FROM {table} WHERE user_id IN "  # noqa: S608
                "(SELECT id FROM users WHERE email LIKE :demo)"
            ),
            {"demo": demo},
        )
    await db.execute(text("DELETE FROM users WHERE email LIKE :demo"), {"demo": demo})


class Seeder:
    def __init__(self, db: AsyncSession, settings: Settings) -> None:
        self.db = db
        self.root = Path(settings.storage_dir)
        self.rng = random.Random(2026)  # noqa: S311 - repeatable demo data
        self.today = date.today()
        self.counts: dict[str, int] = {}
        self.serial = 0

    def add(self, item: Any) -> Any:
        if getattr(item, "id", None) is None:
            item.id = uuid.uuid4()
        self.db.add(item)
        name = type(item).__name__
        self.counts[name] = self.counts.get(name, 0) + 1
        return item

    def person(self) -> str:
        return f"{self.rng.choice(FIRST)} {self.rng.choice(LAST)}"

    async def reference_data(self) -> None:
        self.departments = {
            code: self.add(Department(code=code, name=name))
            for code, name in DEPARTMENTS.items()
        }
        await self.db.flush()
        self.programs = [
            self.add(
                Program(
                    department_id=self.departments[d].id,
                    code=code,
                    name=name,
                    level=level,
                )
            )
            for d, code, name, level in PROGRAMS
        ]
        self.sessions = {
            year: self.add(
                AcademicSession(
                    name=f"{year}-{(year + 1) % 100:02d}",
                    starts_on=date(year, 1, 1),
                    ends_on=date(year, 12, 31),
                )
            )
            for year in range(self.today.year - 7, self.today.year + 1)
        }
        self.templates: dict[str, tuple[WorkflowTemplate, list[StageDefinition]]] = {}
        for level, stages in TEMPLATES.items():
            template = self.add(
                WorkflowTemplate(
                    name=f"{level.title()} research (sample)", level=level, version=1
                )
            )
            await self.db.flush()
            definitions = [
                self.add(
                    StageDefinition(
                        template_id=template.id,
                        position=position,
                        name=name,
                        stage_type=kind,
                        required_document=required,
                    )
                )
                for position, (name, kind, required) in enumerate(stages, 1)
            ]
            self.templates[level] = (template, definitions)
        await self.db.flush()

    async def people(self, password: str) -> None:
        password_hash = await hash_password(password)
        self.faculty: dict[str, list[FacultyProfile]] = {c: [] for c in DEPARTMENTS}
        self.demo: dict[str, FacultyProfile] = {}
        for handle, name, role, code in DEMO_ACCOUNTS:
            email = f"{handle}@{DEMO_DOMAIN}"
            user = self.add(
                User(
                    name=name,
                    email=email,
                    password_hash=password_hash,
                    status=AccountStatus.ACTIVE,
                    proposed_role=role,
                )
            )
            await self.db.flush()
            self.add(RoleAssignment(user_id=user.id, role=role))
            profile = self.add(
                FacultyProfile(
                    user_id=user.id,
                    name=name,
                    email=email,
                    designation="Professor"
                    if "Prof" in name
                    else "Associate Professor",
                    department_id=self.departments[code].id,
                )
            )
            self.demo[handle] = profile
            if role in (Role.FACULTY, Role.DEPARTMENT_COORDINATOR):
                self.faculty[code].append(profile)
        # Link existing real accounts to a profile so they appear as faculty.
        real = await self.db.scalars(
            select(User).where(~User.email.endswith(f"@{DEMO_DOMAIN}"))
        )
        for user in real:
            self.add(
                FacultyProfile(
                    user_id=user.id,
                    name=user.name,
                    email=user.email,
                    designation="Professor",
                    department_id=self.departments["CSE"].id,
                )
            )
        number = 0
        for code in DEPARTMENTS:
            while len(self.faculty[code]) < 6:
                number += 1
                self.faculty[code].append(
                    self.add(
                        FacultyProfile(
                            name=f"Dr. {self.person()}",
                            email=f"teacher{number:02d}@{DEMO_DOMAIN}",
                            designation=DESIGNATIONS[number % 4],
                            department_id=self.departments[code].id,
                        )
                    )
                )
        self.external = self.add(
            FacultyProfile(
                name="Prof. Mizanur Chowdhury (External)",
                email=f"external.examiner@{DEMO_DOMAIN}",
                designation="Professor",
                department_id=self.departments["CSE"].id,
                is_external=True,
            )
        )
        await self.db.flush()

    async def committees(self) -> None:
        self.boards: dict[str, dict[str, tuple[Committee, list[dict[str, str]]]]] = {}
        start = date(self.today.year - 3, 1, 1)
        for code, department in self.departments.items():
            self.boards[code] = {}
            for kind in ("ACPC", "RAC", "Examination Board"):
                committee = self.add(
                    Committee(
                        name=f"{code} {kind}", kind=kind, department_id=department.id
                    )
                )
                await self.db.flush()
                members = self.rng.sample(self.faculty[code], 4)
                if code == "CSE":
                    chair = self.demo["chair.cse"]
                    members = [chair, *[m for m in members if m is not chair][:3]]
                if kind == "Examination Board":
                    members.append(self.external)
                for index, member in enumerate(members):
                    self.add(
                        CommitteeMember(
                            committee_id=committee.id,
                            faculty_id=member.id,
                            role="CHAIR" if index == 0 else "MEMBER",
                            started_on=start,
                        )
                    )
                roster = [
                    {"name": m.name, "role": "CHAIR" if i == 0 else "MEMBER"}
                    for i, m in enumerate(members)
                ]
                self.boards[code][kind] = (committee, roster)
        await self.db.flush()

    def event(
        self, project: ResearchProject, kind: str, message: str, day: date, actor: str
    ) -> None:
        self.add(
            CaseEvent(
                project_id=project.id,
                kind=kind,
                message=message,
                actor_name=actor,
                occurred_at=at(min(day, self.today)),
                created_at=at(min(day, self.today)),
            )
        )

    async def document(
        self,
        project: ResearchProject,
        kind: str,
        title: str,
        day: date,
        by: str,
        versions: int = 1,
    ) -> None:
        item = await documents.new_document(self.db, project.id, kind, title)
        item.created_at = at(day)
        self.counts["Document"] = self.counts.get("Document", 0) + 1
        temp = self.root / "seed.tmp.pdf"
        for number in range(versions):
            content = demo_pdf(temp, project.title, f"{title}, version {number + 1}")
            version = await documents.add_version(
                self.db,
                self.root,
                item,
                f"{project.code}-{kind.lower()}-v{number + 1}.pdf",
                content,
                by,
            )
            version.created_at = at(day + timedelta(days=number * 9))
            await self.db.flush()
        temp.unlink(missing_ok=True)

    async def project(
        self,
        number: int,
        program: Program,
        year: int,
        status: str,
        reached: int | None,
        supervisor: FacultyProfile | None = None,
        legacy: bool = False,
        verified: bool = True,
        current: str = "OPEN",
    ) -> None:
        code = next(
            c for c, d in self.departments.items() if d.id == program.department_id
        )
        template, definitions = self.templates[program.level]
        title = TOPICS[code][number % len(TOPICS[code])]
        if number >= len(TOPICS[code]):
            title += self.rng.choice(
                [": a case study", ": an extended analysis", " in a regional context"]
            )
        started = min(
            date(year, 1 + number % 6, 5 + number % 20), self.today - timedelta(days=60)
        )
        length = len(definitions)
        done = length if status == "COMPLETED" else (reached or 0)
        span = (self.today - started).days
        step = max(7, min(60, span // max(done + 1, 1)))
        completed_on = (
            started + timedelta(days=step * done) if status == "COMPLETED" else None
        )
        project = self.add(
            ResearchProject(
                code=f"RP-{year}-{number + 1:04d}",
                title=title,
                abstract=(
                    f"Demo abstract. This study examines {title[0].lower()}{title[1:]}. "
                    "It reviews related work, proposes a method, and evaluates it with "
                    "data collected for the project."
                ),
                department_id=program.department_id,
                program_id=program.id,
                template_id=template.id,
                status=status,
                source="LEGACY" if legacy else "PORTAL",
                verified=verified,
                started_on=started,
                completed_on=completed_on,
                created_at=at(started),
            )
        )
        await self.db.flush()

        enrollments: list[tuple[Student, Enrollment]] = []
        team = self.rng.choice([1, 2, 3]) if program.level == "BACHELOR" else 1
        for _ in range(team):
            self.serial += 1
            name = self.person()
            student = self.add(
                Student(
                    name=name,
                    email=f"student{self.serial:03d}@{DEMO_DOMAIN}",
                    phone=None,
                    created_at=at(started) + timedelta(seconds=self.serial),
                )
            )
            await self.db.flush()
            enrollment = self.add(
                Enrollment(
                    student_id=student.id,
                    program_id=program.id,
                    session_id=self.sessions[year].id,
                    student_no=f"{year % 100}{code}{self.serial:04d}",
                    status="GRADUATED" if status == "COMPLETED" else "ENROLLED",
                )
            )
            await self.db.flush()
            self.add(ProjectStudent(project_id=project.id, enrollment_id=enrollment.id))
            enrollments.append((student, enrollment))

        pool = [f for f in self.faculty[code]]
        lead = supervisor or self.rng.choice(pool)
        others = [f for f in pool if f.id != lead.id]
        end = completed_on
        if number % 11 == 5:  # a reassignment, kept as history
            former = others.pop()
            changed = started + timedelta(days=step)
            self.add(
                SupervisionAssignment(
                    project_id=project.id,
                    faculty_id=former.id,
                    role="SUPERVISOR",
                    started_on=started,
                    ended_on=changed,
                )
            )
            self.add(
                SupervisionAssignment(
                    project_id=project.id,
                    faculty_id=lead.id,
                    role="SUPERVISOR",
                    started_on=changed,
                    ended_on=end,
                )
            )
            self.event(
                project,
                "supervision.assigned",
                f"Supervisor changed from {former.name} to {lead.name}",
                changed,
                "Demo coordinator",
            )
        else:
            self.add(
                SupervisionAssignment(
                    project_id=project.id,
                    faculty_id=lead.id,
                    role="SUPERVISOR",
                    started_on=started,
                    ended_on=end,
                )
            )
        if number % 3 == 0:
            self.add(
                SupervisionAssignment(
                    project_id=project.id,
                    faculty_id=self.rng.choice(others).id,
                    role="CO_SUPERVISOR",
                    started_on=started,
                    ended_on=end,
                )
            )

        boards = self.boards[code]
        for committee, _ in boards.values():
            self.add(ProjectCommittee(project_id=project.id, committee_id=committee.id))
        self.event(
            project,
            "project.created",
            "Research project registered",
            started,
            "Demo coordinator",
        )

        instances = []
        for index, definition in enumerate(definitions):
            state = (
                "APPROVED" if index < done else ("LOCKED" if index > done else current)
            )
            attempt = (
                2
                if state == "REVISION_REQUIRED"
                or (index == 0 and number % 7 == 3 and index < done)
                else 1
            )
            instances.append(
                self.add(
                    StageInstance(
                        project_id=project.id,
                        definition_id=definition.id,
                        status=state,
                        attempt=attempt,
                    )
                )
            )
        await self.db.flush()

        for index, (definition, instance) in enumerate(
            zip(definitions, instances, strict=True)
        ):
            if instance.status == "LOCKED" or (
                legacy and not verified and index not in (0, length - 1)
            ):
                continue  # unverified legacy records have gaps; nothing is invented
            day = min(
                started + timedelta(days=step * (index + 1)),
                self.today - timedelta(days=1),
            )
            if instance.status == "OPEN":
                continue
            if definition.required_document:
                label = definition.required_document.replace("_", " ").title()
                await self.document(
                    project,
                    definition.required_document,
                    label,
                    day - timedelta(days=3),
                    lead.name,
                    2 if instance.attempt > 1 else 1,
                )
            if (
                definition.stage_type == "PRESENTATION"
                or definition.name == "Final defense"
            ):
                kind = {
                    "Proposal presentation": "PROPOSAL",
                    "Final defense": "FINAL_DEFENSE",
                    "Pre-defense presentation": "PRE_DEFENSE",
                }.get(definition.name, "PROGRESS")
                self.add(
                    Presentation(
                        project_id=project.id,
                        committee_id=boards[
                            "Examination Board" if kind == "FINAL_DEFENSE" else "ACPC"
                        ][0].id,
                        kind=kind,
                        scheduled_at=at(day - timedelta(days=1), 9 + number % 6),
                        venue=f"{code} Seminar Room {1 + number % 3}",
                        status="COMPLETED",
                        remarks="Demo remarks: presented and discussed by the panel.",
                        created_at=at(day - timedelta(days=12)),
                    )
                )
            if instance.status == "SUBMITTED":
                self.event(
                    project,
                    "stage.submitted",
                    f"{definition.name}: submitted (attempt {instance.attempt})",
                    day,
                    lead.name,
                )
                continue
            board = (
                "RAC"
                if definition.name == "RAC approval"
                else (
                    "Examination Board"
                    if definition.name == "Final defense"
                    else "ACPC"
                )
            )
            committee, roster = boards[board]
            outcome = (
                "REVISION_REQUIRED"
                if instance.status in ("REVISION_REQUIRED", "REJECTED")
                else "APPROVED"
            )
            self.add(
                Decision(
                    project_id=project.id,
                    stage_id=instance.id,
                    stage_name=definition.name,
                    attempt=instance.attempt,
                    committee_id=committee.id,
                    outcome=outcome,
                    comment="Demo comment: revise the methodology section."
                    if outcome != "APPROVED"
                    else "Demo comment: the requirements of this stage are satisfied.",
                    resolution_no=f"{code}/{board.split()[0]}/{day.year}/{number + 1:03d}-{index + 1}",
                    decided_by=f"{committee.name}, chaired by {roster[0]['name']}",
                    recorded_by="Demo coordinator",
                    decided_on=day,
                    roster=roster,
                    created_at=at(day, 15),
                )
            )
            self.event(
                project,
                f"stage.{outcome.lower()}",
                f"{definition.name}: {outcome.replace('_', ' ').lower()} (attempt {instance.attempt})",
                day,
                "Demo coordinator",
            )

        submitted = instances[0].status != "OPEN"
        if submitted and not (legacy and not verified):
            first = instances[0].status
            self.add(
                Proposal(
                    project_id=project.id,
                    revision=1,
                    title=title,
                    summary="Demo proposal summary: objectives, method, data and expected contribution of the research.",
                    status="REVISION_REQUIRED"
                    if first == "REVISION_REQUIRED" or instances[0].attempt > 1
                    else first,
                    submitted_on=started + timedelta(days=12),
                    created_at=at(started + timedelta(days=12)),
                )
            )
            if instances[0].attempt > 1 and first == "APPROVED":
                self.add(
                    Proposal(
                        project_id=project.id,
                        revision=2,
                        title=title,
                        summary="Demo revised proposal: the method and timeline were updated as the committee asked.",
                        status="APPROVED",
                        submitted_on=started + timedelta(days=30),
                        created_at=at(started + timedelta(days=30)),
                    )
                )
        if done >= 3 and not (legacy and not verified):
            for k in range(1, 3 if program.level == "BACHELOR" else 4):
                day = min(started + timedelta(days=step * 2 + k * 40), self.today)
                self.add(
                    ProgressReport(
                        project_id=project.id,
                        period=f"Report {k}",
                        summary="Demo progress: literature reviewed, data collection advanced and early results analysed.",
                        percent=min(95, k * 30 + number % 5),
                        feedback="Demo feedback: on track. Document the evaluation plan.",
                        submitted_on=day,
                        created_at=at(day),
                    )
                )

        thesis_index = next(
            i for i, d in enumerate(definitions) if d.name == "Thesis submission"
        )
        if done >= thesis_index - 1:
            passed = status == "COMPLETED"
            state = (
                "PASSED"
                if passed
                else ("UNDER_EXAMINATION" if done > thesis_index else "DRAFT")
            )
            sent = (
                min(started + timedelta(days=step * (thesis_index + 1)), self.today)
                if state != "DRAFT"
                else None
            )
            self.add(
                Thesis(
                    project_id=project.id,
                    title=title,
                    status=state,
                    similarity_percent=None
                    if state == "DRAFT" or (legacy and not verified)
                    else 8 + number % 14,
                    submitted_on=sent,
                    defense_on=completed_on,
                    completed_on=completed_on,
                    created_at=at(sent or started),
                )
            )

        if (status == "COMPLETED" and number % 2 == 0) or (
            program.level in ("PHD", "MPHIL") and done >= 4
        ):
            published = status == "COMPLETED" and number % 4 == 0
            self.add(
                Publication(
                    project_id=project.id,
                    title=title,
                    authors=", ".join([s.name for s, _ in enrollments] + [lead.name]),
                    venue=self.rng.choice(
                        [
                            "Journal of Applied Research (demo)",
                            "International Conference on Applied Science (demo)",
                            "Regional Studies Review (demo)",
                        ]
                    ),
                    venue_type=self.rng.choice(["JOURNAL", "CONFERENCE"]),
                    status="PUBLISHED"
                    if published
                    else self.rng.choice(["SUBMITTED", "UNDER_REVIEW", "ACCEPTED"]),
                    doi=f"10.0000/demo.{year}.{number + 1}" if published else None,
                    published_on=min(completed_on + timedelta(days=90), self.today)
                    if published and completed_on
                    else None,
                    created_at=at(completed_on or started + timedelta(days=100)),
                )
            )

        if status == "COMPLETED" and verified and number % 3 != 2:
            for student, enrollment in enrollments:
                self.counts.setdefault("IssuedDocument", 0)
                serial = self.counts["IssuedDocument"] + 1
                issued = (
                    min(completed_on + timedelta(days=20), self.today)
                    if completed_on
                    else self.today
                )
                self.add(
                    IssuedDocument(
                        project_id=project.id,
                        student_id=student.id,
                        kind="COMPLETION_CERTIFICATE",
                        serial_no=f"CERT-{issued.year}-{serial:05d}",
                        verify_code=secrets.token_urlsafe(24),
                        snapshot={
                            "student": student.name,
                            "student_no": enrollment.student_no,
                            "title": title,
                            "program": program.name,
                            "department": DEPARTMENTS[code],
                            "supervisor": lead.name,
                        },
                        status="ISSUED",
                        issued_by="Mr. Delwar Hossain",
                        issued_on=issued,
                        created_at=at(issued),
                    )
                )
        if status == "COMPLETED":
            self.event(
                project,
                "project.completed",
                "Research completed",
                completed_on or started,
                "Demo coordinator",
            )
        if status in ("ON_HOLD", "DISCONTINUED"):
            self.event(
                project,
                "project.status",
                f"Status changed to {status.replace('_', ' ').lower()} (demo reason)",
                self.today - timedelta(days=30),
                "Demo coordinator",
            )
        if current == "OPEN" and status == "ACTIVE" and number % 4 == 1:
            when = at(self.today + timedelta(days=3 + number % 40), 10 + number % 5)
            self.add(
                Presentation(
                    project_id=project.id,
                    committee_id=boards["ACPC"][0].id,
                    kind="PROGRESS",
                    scheduled_at=when,
                    venue=f"{code} Seminar Room {1 + number % 3}",
                    status="SCHEDULED",
                    remarks="",
                )
            )
        await self.db.flush()

    async def research(self) -> None:
        by_level = {p.code: p for p in self.programs}
        year = self.today.year
        numbers: dict[int, int] = {}

        def take(y: int) -> int:
            numbers[y] = numbers.get(y, -1) + 1
            return numbers[y]

        # Seven years of history, the older part imported as legacy records.
        for y in range(year - 7, year - 1):
            for _, code, _, level in PROGRAMS:
                if level in ("PHD", "MPHIL") and y > year - 4:
                    continue
                if self.rng.random() < 0.62:
                    legacy = y <= year - 5
                    await self.project(
                        take(y),
                        by_level[code],
                        y,
                        "COMPLETED",
                        None,
                        legacy=legacy,
                        verified=not (legacy and self.rng.random() < 0.3),
                    )
        # Running research at every kind of stage.
        states = ["OPEN", "SUBMITTED", "OPEN", "REVISION_REQUIRED", "SUBMITTED", "OPEN"]
        index = 0
        for y in (year - 1, year):
            for _, code, _, level in PROGRAMS:
                program = by_level[code]
                length = len(TEMPLATES[level])
                reached = (index * 2 + (3 if y < year else 0)) % (length - 1)
                supervisor = None
                if code in ("MSC-CSE", "BSC-CSE"):
                    supervisor = self.demo["faculty.cse"]
                await self.project(
                    take(y),
                    program,
                    y,
                    "ACTIVE",
                    reached,
                    supervisor=supervisor,
                    current=states[index % len(states)],
                )
                index += 1
        await self.project(take(year - 1), by_level["MSC-ENV"], year - 1, "ON_HOLD", 3)
        await self.project(take(year - 2), by_level["MBA"], year - 2, "DISCONTINUED", 2)


async def run(wipe: bool) -> None:
    settings = get_settings()
    ensure_local(settings)
    password = os.environ.get("DEMO_PASSWORD") or f"Demo-{secrets.token_hex(4)}-1"
    engine = create_async_engine(settings.database_url)
    async with async_sessionmaker(engine, expire_on_commit=False)() as db:
        if wipe:
            await reset(db)
        elif await db.scalar(select(func.count()).select_from(Department)):
            sys.exit("Research data already exists. Use --reset to replace it.")
        seeder = Seeder(db, settings)
        seeder.root.mkdir(parents=True, exist_ok=True)
        await seeder.reference_data()
        await seeder.people(password)
        await seeder.committees()
        await seeder.research()
        await db.flush()
        await db.execute(text(SYNC_SEQUENCES))
        audit.record(db, "demo.seeded", details={"counts": seeder.counts})
        await db.commit()
    await engine.dispose()
    print("Demo data added:")
    for name, count in sorted(seeder.counts.items()):
        print(f"  {name:22} {count}")
    lines = [
        f"  {handle}@{DEMO_DOMAIN:24} {role}" for handle, _, role, _ in DEMO_ACCOUNTS
    ]
    print("\nDemo sign-in accounts (codes are in var/dev-mail.log):")
    print("\n".join(lines))
    print(f"  password for all of them: {password}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true")
    asyncio.run(run(parser.parse_args().reset))


if __name__ == "__main__":
    main()
