import uuid

from pydantic import BaseModel, ConfigDict


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Output(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Created(BaseModel):
    id: uuid.UUID


class Page[T](BaseModel):
    items: list[T]
    next_cursor: str | None = None
