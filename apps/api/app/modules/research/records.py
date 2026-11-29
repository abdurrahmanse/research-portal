import uuid
from collections.abc import Callable
from typing import Annotated, Any

from fastapi import Query

from app.modules.research.lookups import Brief
from app.shared.records import ProjectRecordOut


class Filters:
    """Query parameters shared by every project record list."""

    def __init__(
        self,
        project_id: uuid.UUID | None = None,
        student_id: uuid.UUID | None = None,
        cursor: str | None = None,
        limit: Annotated[int, Query(ge=1, le=100)] = 25,
    ) -> None:
        self.kwargs: dict[str, Any] = {
            "project_id": project_id,
            "student_id": student_id,
            "cursor": cursor,
            "limit": limit,
        }


def present[T: ProjectRecordOut](
    schema: type[T],
    rows: list[Any],
    projects: dict[uuid.UUID, Brief],
    extra: Callable[[Any], dict[str, Any]] = lambda _: {},
) -> list[T]:
    result = []
    for row in rows:
        project = projects[row.project_id]
        values = {c.key: getattr(row, c.key) for c in row.__table__.columns}
        values |= {"project_code": project.code, "project_title": project.title}
        result.append(schema.model_validate(values | extra(row)))
    return result
