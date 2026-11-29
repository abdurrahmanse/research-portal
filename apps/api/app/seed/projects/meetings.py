"""Presentations and committee decisions."""

from datetime import date, timedelta

from app.modules.presentations.models import Presentation
from app.modules.reviews.models import Decision
from app.modules.workflow.models import StageDefinition, StageInstance
from app.seed.builder import SeedBuilder, at
from app.seed.projects.case import Case, add_event

PRESENTATION_KINDS = {
    "Proposal presentation": "PROPOSAL",
    "Final defense": "FINAL_DEFENSE",
    "Pre-defense presentation": "PRE_DEFENSE",
}
DECIDING_BOARDS = {"RAC approval": "RAC", "Final defense": "Examination Board"}


def _venue(case: Case) -> str:
    return f"{case.department_code} Seminar Room {1 + case.plan.number % 3}"


def add_held_presentation(
    builder: SeedBuilder, case: Case, definition: StageDefinition, day: date
) -> None:
    kind = PRESENTATION_KINDS.get(definition.name, "PROGRESS")
    board = "Examination Board" if kind == "FINAL_DEFENSE" else "ACPC"
    builder.add(
        Presentation(
            project_id=case.project.id,
            committee_id=case.boards[board][0].id,
            kind=kind,
            scheduled_at=at(day - timedelta(days=1), 9 + case.plan.number % 6),
            venue=_venue(case),
            status="COMPLETED",
            remarks="Demo remarks: presented and discussed by the panel.",
            created_at=at(day - timedelta(days=12)),
        )
    )


def add_upcoming_presentation(builder: SeedBuilder, case: Case) -> None:
    number = case.plan.number
    when = at(builder.today + timedelta(days=3 + number % 40), 10 + number % 5)
    builder.add(
        Presentation(
            project_id=case.project.id,
            committee_id=case.boards["ACPC"][0].id,
            kind="PROGRESS",
            scheduled_at=when,
            venue=_venue(case),
            status="SCHEDULED",
            remarks="",
        )
    )


def add_decision(
    builder: SeedBuilder,
    case: Case,
    index: int,
    definition: StageDefinition,
    instance: StageInstance,
    day: date,
) -> None:
    board = DECIDING_BOARDS.get(definition.name, "ACPC")
    committee, roster = case.boards[board]
    refused = instance.status in ("REVISION_REQUIRED", "REJECTED")
    outcome = "REVISION_REQUIRED" if refused else "APPROVED"
    comment = (
        "Demo comment: revise the methodology section."
        if refused
        else "Demo comment: the requirements of this stage are satisfied."
    )
    reference = f"{case.plan.number + 1:03d}-{index + 1}"
    builder.add(
        Decision(
            project_id=case.project.id,
            stage_id=instance.id,
            stage_name=definition.name,
            attempt=instance.attempt,
            committee_id=committee.id,
            outcome=outcome,
            comment=comment,
            resolution_no=(
                f"{case.department_code}/{board.split()[0]}/{day.year}/{reference}"
            ),
            decided_by=f"{committee.name}, chaired by {roster[0]['name']}",
            recorded_by="Demo coordinator",
            decided_on=day,
            roster=roster,
            created_at=at(day, 15),
        )
    )
    readable = outcome.replace("_", " ").lower()
    add_event(
        builder,
        case.project,
        f"stage.{outcome.lower()}",
        f"{definition.name}: {readable} (attempt {instance.attempt})",
        day,
    )
