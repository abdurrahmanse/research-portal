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
from app.modules.academic_structure.router import router as academic_structure_router
from app.modules.administration.router import router as administration_router
from app.modules.archive.router import router as archive_router
from app.modules.audit.router import router as audit_router
from app.modules.authentication.me_router import router as account_router
from app.modules.authentication.router import router as authentication_router
from app.modules.certificates.router import public_router
from app.modules.certificates.router import router as certificates_router
from app.modules.committees.router import router as committees_router
from app.modules.dashboard.router import router as dashboard_router
from app.modules.documents.router import router as documents_router
from app.modules.faculty.router import router as faculty_router
from app.modules.presentations.router import router as presentations_router
from app.modules.progress.router import router as progress_router
from app.modules.proposals.router import router as proposals_router
from app.modules.publications.router import router as publications_router
from app.modules.research.router import router as research_router
from app.modules.reviews.router import router as reviews_router
from app.modules.students.router import router as students_router
from app.modules.thesis.router import router as thesis_router
from app.modules.workflow.router import router as workflow_router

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
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        # The API serves data, never pages. The development docs need scripts.
        if not request.url.path.startswith("/api/docs"):
            response.headers["Content-Security-Policy"] = (
                "default-src 'none'; frame-ancestors 'none'"
            )
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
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
    api.include_router(account_router)
    api.include_router(administration_router)
    for feature_router in (
        academic_structure_router,
        faculty_router,
        students_router,
        research_router,
        workflow_router,
        documents_router,
        proposals_router,
        committees_router,
        reviews_router,
        presentations_router,
        progress_router,
        thesis_router,
        publications_router,
        certificates_router,
        archive_router,
        dashboard_router,
        audit_router,
        public_router,
    ):
        api.include_router(feature_router)
    app.include_router(api)
    return app


def __getattr__(name: str) -> FastAPI:
    # Builds the app only when a server asks for it, so imports need no secrets.
    if name == "app":
        return create_app()
    raise AttributeError(name)
