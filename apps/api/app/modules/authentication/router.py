from fastapi import APIRouter, Depends, Request, Response

from app.modules.authentication import cookies, policies, schemas
from app.modules.authentication.dependencies import CurrentUser, Service, limit
from app.modules.authentication.service import SignedIn

router = APIRouter(prefix="/auth", tags=["authentication"])

send_limit = [Depends(limit(policies.SEND_CODE_LIMIT))]
check_limit = [Depends(limit(policies.CHECK_LIMIT))]


def _finish_sign_in(request: Request, response: Response, result: SignedIn) -> None:
    settings = request.app.state.settings
    cookies.set_session(
        response, settings, result.session_token, result.session_seconds
    )
    cookies.clear_challenge(response)
    if result.trusted_device_token:
        cookies.set_trusted_device(response, settings, result.trusted_device_token)


@router.post("/register/code", status_code=202, dependencies=send_limit)
async def request_registration_code(
    body: schemas.EmailRequest, service: Service
) -> schemas.Message:
    await service.request_registration_code(body.email)
    return schemas.Message(
        message="If this email is approved for teacher access, a code is on its way."
    )


@router.post("/register", status_code=201, dependencies=check_limit)
async def register(body: schemas.RegisterRequest, service: Service) -> schemas.Message:
    await service.register(body.email, body.code, body.name, body.password)
    return schemas.Message(
        message="Registration received. An administrator will review your account."
    )


@router.post("/login", dependencies=[Depends(limit(policies.LOGIN_LIMIT))])
async def login(
    body: schemas.LoginRequest,
    request: Request,
    response: Response,
    service: Service,
) -> schemas.LoginResponse:
    result = await service.login(
        body.email,
        body.password,
        request.cookies.get(cookies.TRUSTED_DEVICE),
        request.cookies.get(cookies.SESSION),
    )
    if isinstance(result, SignedIn):
        _finish_sign_in(request, response, result)
        return schemas.LoginResponse(status="signed_in")
    cookies.set_challenge(response, request.app.state.settings, result.challenge_token)
    return schemas.LoginResponse(status="code_required")


@router.post("/login/code", status_code=202, dependencies=send_limit)
async def resend_login_code(request: Request, service: Service) -> schemas.Message:
    await service.resend_login_code(request.cookies.get(cookies.CHALLENGE))
    return schemas.Message(
        message="A new code is sent if 60 seconds have passed since the last one."
    )


@router.post("/login/verify", dependencies=check_limit)
async def verify_login(
    body: schemas.VerifyLoginRequest,
    request: Request,
    response: Response,
    service: Service,
) -> schemas.LoginResponse:
    result = await service.verify_login(
        request.cookies.get(cookies.CHALLENGE),
        body.code,
        body.trust_device,
        request.cookies.get(cookies.SESSION),
    )
    _finish_sign_in(request, response, result)
    return schemas.LoginResponse(status="signed_in")


@router.get("/me")
async def me(user: CurrentUser) -> schemas.UserResponse:
    return schemas.UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        roles=list(user.roles),
        permissions=sorted(user.permissions),
    )


@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response, service: Service) -> None:
    await service.logout(request.cookies.get(cookies.SESSION))
    cookies.clear_session(response)
    cookies.clear_challenge(response)


@router.post("/password/code", status_code=202, dependencies=send_limit)
async def request_password_reset(
    body: schemas.EmailRequest, service: Service
) -> schemas.Message:
    await service.request_password_reset(body.email)
    return schemas.Message(
        message="If an account exists for this email, a code is on its way."
    )


@router.post("/password/reset", dependencies=check_limit)
async def reset_password(
    body: schemas.ResetPasswordRequest, service: Service
) -> schemas.Message:
    await service.reset_password(body.email, body.code, body.password)
    return schemas.Message(message="Your password has been changed.")
