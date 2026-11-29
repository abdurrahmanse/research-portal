from datetime import timedelta

from fastapi import Response

from app.core.config import Settings
from app.modules.authentication import policies

SESSION = "rp_session"
CHALLENGE = "rp_challenge"
TRUSTED_DEVICE = "rp_trusted_device"

# The browser sends sign-in cookies only to the authentication endpoints.
_AUTH_PATH = "/api/v1/auth"


def _set(
    response: Response,
    settings: Settings,
    name: str,
    value: str,
    ttl: timedelta,
    path: str,
) -> None:
    response.set_cookie(
        name,
        value,
        max_age=int(ttl.total_seconds()),
        path=path,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
    )


def set_session(
    response: Response, settings: Settings, token: str, seconds: int
) -> None:
    _set(response, settings, SESSION, token, timedelta(seconds=seconds), "/")


def set_challenge(response: Response, settings: Settings, token: str) -> None:
    _set(response, settings, CHALLENGE, token, policies.LOGIN_CHALLENGE_TTL, _AUTH_PATH)


def set_trusted_device(response: Response, settings: Settings, token: str) -> None:
    _set(
        response,
        settings,
        TRUSTED_DEVICE,
        token,
        policies.TRUSTED_DEVICE_TTL,
        _AUTH_PATH,
    )


def clear_session(response: Response) -> None:
    response.delete_cookie(SESSION, path="/")


def clear_challenge(response: Response) -> None:
    response.delete_cookie(CHALLENGE, path=_AUTH_PATH)
