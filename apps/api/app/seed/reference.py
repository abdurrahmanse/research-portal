"""Departments, programs, academic sessions and sample workflow templates."""

from dataclasses import dataclass
from datetime import date

from app.modules.academic_structure.models import AcademicSession, Department, Program
from app.modules.workflow.models import StageDefinition, WorkflowTemplate
from app.seed.builder import SeedBuilder
from app.seed.data.academics import DEPARTMENTS, PROGRAMS, TEMPLATES


@dataclass(frozen=True, slots=True)
class Reference:
    departments: dict[str, Department]
    programs: list[Program]
    sessions: dict[int, AcademicSession]
    templates: dict[str, tuple[WorkflowTemplate, list[StageDefinition]]]


async def build_reference(builder: SeedBuilder) -> Reference:
    departments = {
        code: builder.add(Department(code=code, name=name))
        for code, name in DEPARTMENTS.items()
    }
    await builder.db.flush()
    programs = [
        builder.add(
            Program(department_id=departments[d].id, code=code, name=name, level=level)
        )
        for d, code, name, level in PROGRAMS
    ]
    sessions = {
        year: builder.add(
            AcademicSession(
                name=f"{year}-{(year + 1) % 100:02d}",
                starts_on=date(year, 1, 1),
                ends_on=date(year, 12, 31),
            )
        )
        for year in range(builder.today.year - 7, builder.today.year + 1)
    }
    templates = await _templates(builder)
    return Reference(departments, programs, sessions, templates)


async def _templates(
    builder: SeedBuilder,
) -> dict[str, tuple[WorkflowTemplate, list[StageDefinition]]]:
    templates: dict[str, tuple[WorkflowTemplate, list[StageDefinition]]] = {}
    for level, stages in TEMPLATES.items():
        template = builder.add(
            WorkflowTemplate(
                name=f"{level.title()} research (sample)", level=level, version=1
            )
        )
        await builder.db.flush()
        definitions = [
            builder.add(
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
        templates[level] = (template, definitions)
    await builder.db.flush()
    return templates
