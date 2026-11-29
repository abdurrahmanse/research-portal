"""Builds one project in the order its history happened."""

from datetime import timedelta

from app.seed.builder import SeedBuilder
from app.seed.projects.case import Case, ProjectPlan, add_event
from app.seed.projects.meetings import add_upcoming_presentation
from app.seed.projects.outcomes import add_certificates, add_publication
from app.seed.projects.register import register
from app.seed.projects.stages import add_stage_history, add_stages
from app.seed.projects.team import add_mandates, add_students, add_supervision
from app.seed.projects.work import add_progress_reports, add_proposals, add_thesis
from app.seed.world import World


async def build_project(builder: SeedBuilder, world: World, plan: ProjectPlan) -> None:
    case = await register(builder, world, plan)
    await add_students(builder, world, case)
    add_supervision(builder, world, case)
    add_mandates(builder, case)
    add_event(
        builder,
        case.project,
        "project.created",
        "Research project registered",
        case.project.started_on,
    )
    await add_stages(builder, case)
    await add_stage_history(builder, case)
    add_proposals(builder, case)
    add_progress_reports(builder, case)
    add_thesis(builder, case)
    add_publication(builder, case)
    add_certificates(builder, case)
    _add_status_events(builder, case)
    if plan.current == "OPEN" and plan.status == "ACTIVE" and plan.number % 4 == 1:
        add_upcoming_presentation(builder, case)
    await builder.db.flush()


def _add_status_events(builder: SeedBuilder, case: Case) -> None:
    status, project = case.plan.status, case.project
    if status == "COMPLETED":
        add_event(
            builder,
            project,
            "project.completed",
            "Research completed",
            project.completed_on or project.started_on,
        )
    if status in ("ON_HOLD", "DISCONTINUED"):
        add_event(
            builder,
            project,
            "project.status",
            f"Status changed to {status.replace('_', ' ').lower()} (demo reason)",
            builder.today - timedelta(days=30),
        )
