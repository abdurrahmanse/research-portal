"""The project's stages and what happened at each one."""

from datetime import date, timedelta

from app.modules.workflow.models import StageDefinition, StageInstance
from app.seed.builder import SeedBuilder
from app.seed.documents import add_document
from app.seed.projects.case import Case, add_event
from app.seed.projects.meetings import add_decision, add_held_presentation


def _state(case: Case, index: int) -> str:
    if index < case.done:
        return "APPROVED"
    return "LOCKED" if index > case.done else case.plan.current


def _attempt(case: Case, index: int, state: str) -> int:
    revised_earlier = index == 0 and case.plan.number % 7 == 3 and index < case.done
    return 2 if state == "REVISION_REQUIRED" or revised_earlier else 1


async def add_stages(builder: SeedBuilder, case: Case) -> None:
    for index, definition in enumerate(case.definitions):
        state = _state(case, index)
        case.instances.append(
            builder.add(
                StageInstance(
                    project_id=case.project.id,
                    definition_id=definition.id,
                    status=state,
                    attempt=_attempt(case, index, state),
                )
            )
        )
    await builder.db.flush()


def _has_record(case: Case, index: int, status: str) -> bool:
    if status in ("LOCKED", "OPEN"):
        return False
    ends = (0, len(case.definitions) - 1)
    return not (case.plan.unverified_legacy and index not in ends)


def _is_presented(definition: StageDefinition) -> bool:
    return definition.stage_type == "PRESENTATION" or definition.name == "Final defense"


async def _add_required_document(
    builder: SeedBuilder,
    case: Case,
    definition: StageDefinition,
    instance: StageInstance,
    day: date,
) -> None:
    if not definition.required_document:
        return
    await add_document(
        builder,
        case.project,
        definition.required_document,
        definition.required_document.replace("_", " ").title(),
        day - timedelta(days=3),
        case.lead.name,
        2 if instance.attempt > 1 else 1,
    )


async def add_stage_history(builder: SeedBuilder, case: Case) -> None:
    pairs = zip(case.definitions, case.instances, strict=True)
    for index, (definition, instance) in enumerate(pairs):
        if not _has_record(case, index, instance.status):
            continue
        day = min(case.day_after(index + 1), builder.today - timedelta(days=1))
        await _add_required_document(builder, case, definition, instance, day)
        if _is_presented(definition):
            add_held_presentation(builder, case, definition, day)
        if instance.status == "SUBMITTED":
            add_event(
                builder,
                case.project,
                "stage.submitted",
                f"{definition.name}: submitted (attempt {instance.attempt})",
                day,
                case.lead.name,
            )
        else:
            add_decision(builder, case, index, definition, instance, day)
