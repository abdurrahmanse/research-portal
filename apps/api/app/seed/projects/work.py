"""Proposals, progress reports and the thesis."""

from datetime import timedelta

from app.modules.progress.models import ProgressReport
from app.modules.proposals.models import Proposal
from app.modules.thesis.models import Thesis
from app.seed.builder import SeedBuilder, at
from app.seed.projects.case import Case


def _add_proposal(
    builder: SeedBuilder,
    case: Case,
    revision: int,
    status: str,
    summary: str,
    after_days: int,
) -> None:
    day = case.project.started_on + timedelta(days=after_days)
    builder.add(
        Proposal(
            project_id=case.project.id,
            revision=revision,
            title=case.project.title,
            summary=summary,
            status=status,
            submitted_on=day,
            created_at=at(day),
        )
    )


def add_proposals(builder: SeedBuilder, case: Case) -> None:
    first = case.instances[0]
    if first.status == "OPEN" or case.plan.unverified_legacy:
        return
    revised = first.attempt > 1
    status = (
        "REVISION_REQUIRED"
        if first.status == "REVISION_REQUIRED" or revised
        else first.status
    )
    _add_proposal(
        builder,
        case,
        1,
        status,
        "Demo proposal summary: objectives, method, data and expected "
        "contribution of the research.",
        12,
    )
    if revised and first.status == "APPROVED":
        _add_proposal(
            builder,
            case,
            2,
            "APPROVED",
            "Demo revised proposal: the method and timeline were updated as the "
            "committee asked.",
            30,
        )


def add_progress_reports(builder: SeedBuilder, case: Case) -> None:
    if case.done < 3 or case.plan.unverified_legacy:
        return
    for k in range(1, 3 if case.plan.program.level == "BACHELOR" else 4):
        day = min(case.day_after(2) + timedelta(days=k * 40), builder.today)
        builder.add(
            ProgressReport(
                project_id=case.project.id,
                period=f"Report {k}",
                summary="Demo progress: literature reviewed, data collection "
                "advanced and early results analysed.",
                percent=min(95, k * 30 + case.plan.number % 5),
                feedback="Demo feedback: on track. Document the evaluation plan.",
                submitted_on=day,
                created_at=at(day),
            )
        )


def add_thesis(builder: SeedBuilder, case: Case) -> None:
    thesis_index = next(
        i for i, d in enumerate(case.definitions) if d.name == "Thesis submission"
    )
    if case.done < thesis_index - 1:
        return
    if case.plan.status == "COMPLETED":
        state = "PASSED"
    else:
        state = "UNDER_EXAMINATION" if case.done > thesis_index else "DRAFT"
    draft = state == "DRAFT"
    sent = None if draft else min(case.day_after(thesis_index + 1), builder.today)
    unknown = draft or case.plan.unverified_legacy
    builder.add(
        Thesis(
            project_id=case.project.id,
            title=case.project.title,
            status=state,
            similarity_percent=None if unknown else 8 + case.plan.number % 14,
            submitted_on=sent,
            defense_on=case.project.completed_on,
            completed_on=case.project.completed_on,
            created_at=at(sent or case.project.started_on),
        )
    )
