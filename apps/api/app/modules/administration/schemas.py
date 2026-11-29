import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.authentication.public import AccountStatus, Email, Role


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ApprovalRequest(Request):
    roles: list[Role] = Field(min_length=1)


class InvitationRequest(Request):
    email: Email
    proposed_role: Role = Role.FACULTY


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: str
    status: AccountStatus
    proposed_role: Role
    roles: list[Role]
    created_at: datetime


class InvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    proposed_role: Role
    state: Literal["OPEN", "EXPIRED", "REGISTERED", "REVOKED"]
    expires_at: datetime
    created_at: datetime


class DeliveryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    recipient: str | None
    subject: str | None
    status: str
    attempts: int
    last_error: str | None
    created_at: datetime


class AccountPage(BaseModel):
    items: list[AccountResponse]
    next_cursor: str | None


class InvitationPage(BaseModel):
    items: list[InvitationResponse]
    next_cursor: str | None
