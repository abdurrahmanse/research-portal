"""Which research projects exist: past, running, paused and stopped."""

from collections import defaultdict
from itertools import count

from app.seed.builder import SeedBuilder
from app.seed.data.academics import PROGRAMS, TEMPLATES
from app.seed.projects.build import build_project
from app.seed.projects.case import ProjectPlan
from app.seed.world import World

# Cycled over running research so that every kind of stage state appears.
RUNNING_STATES = [
    "OPEN",
    "SUBMITTED",
    "OPEN",
    "REVISION_REQUIRED",
    "SUBMITTED",
    "OPEN",
]


async def build_portfolio(builder: SeedBuilder, world: World) -> None:
    # Project codes are numbered from zero within each year.
    numbers: defaultdict[int, count[int]] = defaultdict(count)
    await _history(builder, world, numbers)
    await _running(builder, world, numbers)
    await _stopped(builder, world, numbers)


async def _history(
    builder: SeedBuilder, world: World, numbers: defaultdict[int, "count[int]"]
) -> None:
    """Seven years of history, the older part imported as legacy records."""
    programs = {p.code: p for p in world.reference.programs}
    year = builder.today.year
    for y in range(year - 7, year - 1):
        for _, code, _, level in PROGRAMS:
            if level in ("PHD", "MPHIL") and y > year - 4:
                continue
            if builder.rng.random() >= 0.62:
                continue
            legacy = y <= year - 5
            plan = ProjectPlan(
                number=next(numbers[y]),
                program=programs[code],
                year=y,
                status="COMPLETED",
                legacy=legacy,
                verified=not (legacy and builder.rng.random() < 0.3),
            )
            await build_project(builder, world, plan)


async def _running(
    builder: SeedBuilder, world: World, numbers: defaultdict[int, "count[int]"]
) -> None:
    """Running research at every kind of stage."""
    programs = {p.code: p for p in world.reference.programs}
    year = builder.today.year
    index = 0
    for y in (year - 1, year):
        for _, code, _, level in PROGRAMS:
            length = len(TEMPLATES[level])
            supervisor = None
            if code in ("MSC-CSE", "BSC-CSE"):
                supervisor = world.people.demo["faculty.cse"]
            plan = ProjectPlan(
                number=next(numbers[y]),
                program=programs[code],
                year=y,
                status="ACTIVE",
                reached=(index * 2 + (3 if y < year else 0)) % (length - 1),
                supervisor=supervisor,
                current=RUNNING_STATES[index % len(RUNNING_STATES)],
            )
            await build_project(builder, world, plan)
            index += 1


async def _stopped(
    builder: SeedBuilder, world: World, numbers: defaultdict[int, "count[int]"]
) -> None:
    programs = {p.code: p for p in world.reference.programs}
    year = builder.today.year
    for code, y, status, reached in (
        ("MSC-ENV", year - 1, "ON_HOLD", 3),
        ("MBA", year - 2, "DISCONTINUED", 2),
    ):
        plan = ProjectPlan(
            number=next(numbers[y]),
            program=programs[code],
            year=y,
            status=status,
            reached=reached,
        )
        await build_project(builder, world, plan)
