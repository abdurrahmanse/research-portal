import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from app.modules.authentication import policies
from app.modules.authentication.models import Role
from app.modules.authentication.policies import Permission


def _strong(password: str) -> str:
    if problem := policies.password_problem(password):
        raise ValueError(problem)
    return password


Email = Annotated[EmailStr, AfterValidator(str.lower)]
NewPassword = Annotated[str, AfterValidator(_strong)]
Code = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, pattern=rf"^[0-9]{{{policies.CODE_LENGTH}}}$"
    ),
]
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)
]


class Request(BaseModel):
    # Unknown fields such as "role" are rejected, not silently ignored.
    model_config = ConfigDict(extra="forbid")


class EmailRequest(Request):
    email: Email


class RegisterRequest(Request):
    email: Email
    code: Code
    name: Name
    password: NewPassword


class LoginRequest(Request):
    email: Email
    password: Annotated[
        str, Field(min_length=1, max_length=policies.PASSWORD_MAX_LENGTH)
    ]


class VerifyLoginRequest(Request):
    code: Code
    trust_device: bool = False


class ResetPasswordRequest(Request):
    email: Email
    code: Code
    password: NewPassword


class ProfileRequest(Request):
    name: Name


class ChangePasswordRequest(Request):
    current_password: Annotated[
        str, Field(min_length=1, max_length=policies.PASSWORD_MAX_LENGTH)
    ]
    new_password: NewPassword


class SignInResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    current: bool
    ip_address: str | None
    user_agent: str | None
    created_at: datetime
    expires_at: datetime


class Message(BaseModel):
    message: str


class LoginResponse(BaseModel):
    status: Literal["signed_in", "code_required"]


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: str
    roles: list[Role]
    permissions: list[Permission]
