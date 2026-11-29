from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.infrastructure import rate_limit
from app.infrastructure.database import get_db
from app.modules import audit
from app.modules.authentication import cookies, policies
from app.modules.authentication.accounts import AccountService
from app.modules.authentication.service import AuthService, Principal

Database = Annotated[AsyncSession, Depends(get_db)]


def _client_ip(request: Request) -> str:
    # Never read X-Forwarded-For here: clients can forge it. Uvicorn applies it
    # only when started with --proxy-headers behind a proxy that overwrites it.
    return request.client.host if request.client else "unknown"


def request_info(request: Request) -> audit.RequestInfo:
    return audit.RequestInfo(_client_ip(request), request.headers.get("user-agent"))


def get_auth_service(request: Request, db: Database) -> AuthService:
    return AuthService(
        db, request.app.state.redis, request.app.state.settings, request_info(request)
    )


def get_account_service(request: Request, db: Database) -> AccountService:
    return AccountService(db, request.app.state.settings, request_info(request))


Service = Annotated[AuthService, Depends(get_auth_service)]
Accounts = Annotated[AccountService, Depends(get_account_service)]


def limit(rule: policies.RouteLimit) -> Callable[[Request], Awaitable[None]]:
    async def dependency(request: Request) -> None:
        prefix = request.app.state.settings.redis_prefix
        key = f"{prefix}:limit:{request.url.path}:{_client_ip(request)}"
        await rate_limit.enforce(
            request.app.state.redis, key, rule.limit, rule.window_seconds
        )

    return dependency


async def require_user(request: Request, service: Service) -> Principal:
    """Every protected endpoint of every module depends on this."""
    principal = await service.principal(request.cookies.get(cookies.SESSION))
    if principal is None:
        raise AppError(401, "NOT_AUTHENTICATED", "Sign in to continue.")
    return principal


CurrentUser = Annotated[Principal, Depends(require_user)]


def require_permission(
    permission: policies.Permission,
) -> Callable[[Principal], Awaitable[Principal]]:
    async def dependency(user: CurrentUser) -> Principal:
        if permission not in user.permissions:
            raise AppError(403, "FORBIDDEN", "You do not have access to this.")
        return user

    return dependency
