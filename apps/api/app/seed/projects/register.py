"""The project record itself."""

from datetime import date, timedelta

from app.modules.research.models import ResearchProject
from app.seed.builder import SeedBuilder, at
from app.seed.data.topics import TOPICS
from app.seed.projects.case import Case, ProjectPlan
from app.seed.world import World

TITLE_VARIANTS = [
    ": a case study",
    ": an extended analysis",
    " in a regional context",
]


def _title(builder: SeedBuilder, code: str, number: int) -> str:
    title = TOPICS[code][number % len(TOPICS[code])]
    if number >= len(TOPICS[code]):
        title += builder.rng.choice(TITLE_VARIANTS)
    return title


async def register(builder: SeedBuilder, world: World, plan: ProjectPlan) -> Case:
    number, program, year = plan.number, plan.program, plan.year
    code = next(
        c
        for c, d in world.reference.departments.items()
        if d.id == program.department_id
    )
    template, definitions = world.reference.templates[program.level]
    title = _title(builder, code, number)
    started = min(
        date(year, 1 + number % 6, 5 + number % 20),
        builder.today - timedelta(days=60),
    )
    completed = plan.status == "COMPLETED"
    done = len(definitions) if completed else (plan.reached or 0)
    span = (builder.today - started).days
    step = max(7, min(60, span // max(done + 1, 1)))
    project = builder.add(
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
            status=plan.status,
            source="LEGACY" if plan.legacy else "PORTAL",
            verified=plan.verified,
            started_on=started,
            completed_on=(started + timedelta(days=step * done) if completed else None),
            created_at=at(started),
        )
    )
    await builder.db.flush()
    return Case(
        plan, code, project, definitions, world.boards[code], done=done, step=step
    )
