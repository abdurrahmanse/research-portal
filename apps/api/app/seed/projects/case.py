"""What is asked for, and what has been built so far."""

from dataclasses import dataclass, field
from datetime import date, timedelta

from app.modules.academic_structure.models import Program
from app.modules.faculty.models import FacultyProfile
from app.modules.research.models import ResearchProject
from app.modules.students.models import Enrollment, Student
from app.modules.workflow.models import CaseEvent, StageDefinition, StageInstance
from app.seed.builder import SeedBuilder, at
from app.seed.committees import Board


@dataclass(frozen=True, slots=True)
class ProjectPlan:
    number: int
    program: Program
    year: int
    status: str
    # How many stages are approved, for research that is not completed.
    reached: int | None = None
    supervisor: FacultyProfile | None = None
    legacy: bool = False
    verified: bool = True
    # The state of the first stage that is not approved.
    current: str = "OPEN"

    @property
    def unverified_legacy(self) -> bool:
        """Such records have gaps; nothing is invented for them."""
        return self.legacy and not self.verified


@dataclass(slots=True)
class Case:
    plan: ProjectPlan
    department_code: str
    project: ResearchProject
    definitions: list[StageDefinition]
    boards: dict[str, Board]
    # Approved stages, and the days between two stages.
    done: int
    step: int
    members: list[tuple[Student, Enrollment]] = field(default_factory=list)
    instances: list[StageInstance] = field(default_factory=list)
    lead: FacultyProfile = field(init=False)

    def day_after(self, steps: int) -> date:
        return self.project.started_on + timedelta(days=self.step * steps)


def add_event(
    builder: SeedBuilder,
    project: ResearchProject,
    kind: str,
    message: str,
    day: date,
    actor: str = "Demo coordinator",
) -> None:
    """A timeline entry, never dated in the future."""
    builder.add(
        CaseEvent(
            project_id=project.id,
            kind=kind,
            message=message,
            actor_name=actor,
            occurred_at=at(min(day, builder.today)),
            created_at=at(min(day, builder.today)),
        )
    )
