"""The signed-in user's own account: profile, password and sign-ins."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response

from app.modules.authentication import cookies, policies, schemas
from app.modules.authentication.account_settings import AccountSettings
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    limit,
    request_info,
)

router = APIRouter(prefix="/auth/me", tags=["account settings"])


def get_settings_service(request: Request, db: Database) -> AccountSettings:
    return AccountSettings(
        db, request.app.state.redis, request.app.state.settings, request_info(request)
    )


Settings = Annotated[AccountSettings, Depends(get_settings_service)]


def _token(request: Request) -> str:
    # `CurrentUser` has already proved that this cookie is a live session.
    return request.cookies[cookies.SESSION]


@router.patch("", status_code=204)
async def update_profile(
    body: schemas.ProfileRequest, user: CurrentUser, service: Settings
) -> None:
    await service.rename(user, body.name)


@router.post(
    "/password", status_code=204, dependencies=[Depends(limit(policies.CHECK_LIMIT))]
)
async def change_password(
    body: schemas.ChangePasswordRequest,
    request: Request,
    user: CurrentUser,
    service: Settings,
) -> None:
    await service.change_password(
        user, body.current_password, body.new_password, _token(request)
    )


@router.get("/sessions")
async def list_sessions(
    request: Request, user: CurrentUser, service: Settings
) -> list[schemas.SignInResponse]:
    items = await service.sessions(user, _token(request))
    return [schemas.SignInResponse.model_validate(item) for item in items]


@router.delete("/sessions/{session_id}", status_code=204)
async def revoke_session(
    session_id: uuid.UUID, user: CurrentUser, service: Settings
) -> None:
    await service.revoke_session(user, session_id)


@router.get("/devices")
async def list_devices(
    user: CurrentUser, service: Settings
) -> list[schemas.SignInResponse]:
    items = await service.devices(user)
    return [schemas.SignInResponse.model_validate(item) for item in items]


@router.delete("/devices/{device_id}", status_code=204)
async def forget_device(
    device_id: uuid.UUID, user: CurrentUser, service: Settings
) -> None:
    await service.forget_device(user, device_id)


@router.post("/sign-out-everywhere", status_code=204)
async def sign_out_everywhere(
    response: Response, user: CurrentUser, service: Settings
) -> None:
    await service.sign_out_everywhere(user)
    cookies.clear_session(response)
    cookies.clear_challenge(response)
