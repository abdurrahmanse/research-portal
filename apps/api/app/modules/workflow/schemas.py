import uuid

from app.shared.schemas import Output


class DefinitionOut(Output):
    position: int
    name: str
    stage_type: str
    required_document: str | None


class TemplateOut(Output):
    id: uuid.UUID
    name: str
    level: str
    version: int
    is_active: bool
    stages: list[DefinitionOut]
