import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

import structlog
from fastapi import APIRouter, FastAPI, Request, Response
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import Settings, get_settings
from app.core.errors import error_response, register_error_handlers
from app.core.logging import configure_logging
from app.modules.administration.router import router as administration_router
from app.modules.authentication.router import router as authentication_router

UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        configure_logging(json_output=settings.is_production)
        engine = create_async_engine(settings.database_url, pool_pre_ping=True)
        redis = Redis.from_url(settings.redis_url, decode_responses=True)
        app.state.session_factory = async_sessionmaker(engine, expire_on_commit=False)
        app.state.redis = redis
        try:
            yield
        finally:
            await redis.aclose()
            await engine.dispose()

    show_docs = not settings.is_production
    app = FastAPI(
        title="Research Portal API",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/api/docs" if show_docs else None,
        openapi_url="/api/openapi.json" if show_docs else None,
        redoc_url=None,
    )
    app.state.settings = settings
    register_error_handlers(app)

    @app.middleware("http")
    async def guard(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request_id = uuid.uuid4().hex
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)
        # CSRF protection for cookie authentication: browsers always send
        # Origin on cross-site writes and scripts cannot forge it.
        if (
            request.method in UNSAFE_METHODS
            and request.headers.get("origin") != settings.allowed_origin
        ):
            response: Response = error_response(
                403, "BAD_ORIGIN", "This request origin is not allowed."
            )
        else:
            response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    api = APIRouter(prefix="/api/v1")

    @api.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        """Liveness: the process answers."""
        return {"status": "ok"}

    @api.get("/health/ready", tags=["system"])
    async def ready(request: Request) -> dict[str, str]:
        """Readiness: PostgreSQL and Redis answer."""
        async with request.app.state.session_factory() as db:
            await db.execute(text("SELECT 1"))
        await request.app.state.redis.ping()
        return {"status": "ready"}

    # Each module adds its router here.
    api.include_router(authentication_router)
    api.include_router(administration_router)
    app.include_router(api)
    return app


def __getattr__(name: str) -> FastAPI:
    # Builds the app only when a server asks for it, so imports need no secrets.
    if name == "app":
        return create_app()
    raise AttributeError(name)
