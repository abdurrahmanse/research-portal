"""Runs against real local PostgreSQL and Redis, using a separate test database
(recreated on every run) and Redis database 15."""

import asyncio
import json
import os
import re
from collections.abc import AsyncIterator, Awaitable, Callable
from pathlib import Path

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from asgi_lifespan import LifespanManager
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.core.config import Settings
from app.infrastructure.email import EmailMessage
from app.infrastructure.outbox import deliver_next
from app.main import create_app
from app.modules.authentication.public import AccountService, Role

ROOT = Path(__file__).parents[1]
DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+asyncpg://localhost:5432/research_portal_test"
)
REDIS_URL = os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/15")
APP_URL = "http://localhost:3001"
PASSWORD = "correct-horse-42"
SECRET = "test-secret-that-is-long-enough-for-tests"
API = "/api/v1/auth"
ADMIN = "/api/v1/admin"


class Inbox:
    """Receives mail only when the outbox is drained, as the worker would."""

    def __init__(self, app: FastAPI) -> None:
        self._app = app
        self.messages: list[EmailMessage] = []

    async def send(self, message: EmailMessage) -> None:
        self.messages.append(message)

    async def deliver(self) -> None:
        while await deliver_next(self._app.state.session_factory, self, SECRET):
            pass

    async def to(self, email: str) -> list[EmailMessage]:
        await self.deliver()
        return [m for m in self.messages if m.to == email]

    async def codes_to(self, email: str) -> list[EmailMessage]:
        return [m for m in await self.to(email) if re.search(r"\n\d{6}\n", m.text)]

    async def code(self, email: str) -> str:
        for message in reversed(await self.to(email)):
            if match := re.search(r"\b\d{6}\b", message.text):
                return match.group()
        raise AssertionError(f"No code was sent to {email}: {json.dumps(email)}")


def make_settings() -> Settings:
    return Settings(
        _env_file=None,
        environment="test",
        database_url=DATABASE_URL,
        redis_url=REDIS_URL,
        redis_prefix="rp-test",
        app_url=APP_URL,
        secret_key=SECRET,
        email_driver="console",
    )


async def _recreate_database() -> None:
    url = DATABASE_URL.replace("+asyncpg", "")
    server, name = url.rsplit("/", 1)
    if not name.endswith("_test"):
        raise RuntimeError("Refusing to drop a database whose name lacks `_test`")
    connection = await asyncpg.connect(f"{server}/postgres")
    try:
        await connection.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        await connection.execute(f'CREATE DATABASE "{name}"')
    finally:
        await connection.close()


def alembic_config() -> Config:
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", DATABASE_URL)
    return config


@pytest.fixture(scope="session", autouse=True)
def database() -> None:
    asyncio.run(_recreate_database())
    config = alembic_config()
    # Upgrade, downgrade, upgrade: proves the migrations are reversible.
    command.upgrade(config, "head")
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    command.check(config)


async def clear_redis(app: FastAPI, pattern: str = "rp-test:*") -> None:
    keys = [key async for key in app.state.redis.scan_iter(pattern)]
    if keys:
        await app.state.redis.delete(*keys)


@pytest.fixture
async def app() -> AsyncIterator[FastAPI]:
    application = create_app(make_settings())
    async with LifespanManager(application):
        await clear_redis(application)
        async with application.state.session_factory() as db:
            # Test-only: skips the append-only triggers while emptying tables.
            await db.execute(text("SET LOCAL session_replication_role = replica"))
            await db.execute(
                text(
                    "TRUNCATE users, role_assignments, teacher_invitations, "
                    "user_sessions, trusted_devices, email_outbox, departments, "
                    "workflow_templates, academic_sessions, students CASCADE"
                )
            )
            await db.commit()
        yield application
        await clear_redis(application)


@pytest.fixture
def inbox(app: FastAPI) -> Inbox:
    return Inbox(app)


ClientFactory = Callable[[], AsyncClient]


@pytest.fixture
async def new_browser(app: FastAPI) -> AsyncIterator[ClientFactory]:
    """Each client keeps its own cookies, like a separate browser."""
    clients: list[AsyncClient] = []

    def create() -> AsyncClient:
        client = AsyncClient(
            transport=ASGITransport(app=app),
            base_url=APP_URL,
            headers={"origin": APP_URL},
        )
        clients.append(client)
        return client

    yield create
    for client in clients:
        await client.aclose()


@pytest.fixture
def client(new_browser: ClientFactory) -> AsyncClient:
    return new_browser()


AccountsAction = Callable[..., Awaitable[object]]


@pytest.fixture
def operate(app: FastAPI) -> AccountsAction:
    """Runs an account operation as the command line would (no actor)."""

    async def run(name: str, *args: object) -> object:
        async with app.state.session_factory() as db:
            service = AccountService(db, app.state.settings)
            return await getattr(service, name)(*args)

    return run


@pytest.fixture
def invite(operate: AccountsAction) -> Callable[..., Awaitable[None]]:
    async def create(email: str, role: Role = Role.FACULTY) -> None:
        await operate("invite", email, role, None)

    return create


@pytest.fixture
def register(
    new_browser: ClientFactory,
    inbox: Inbox,
    invite: Callable[..., Awaitable[None]],
) -> Callable[..., Awaitable[None]]:
    """Invites and registers; the account then waits for approval."""

    async def create(email: str, role: Role = Role.FACULTY) -> None:
        await invite(email, role)
        browser = new_browser()
        await browser.post(f"{API}/register/code", json={"email": email})
        response = await browser.post(
            f"{API}/register",
            json={
                "email": email,
                "code": await inbox.code(email),
                "name": "Test Teacher",
                "password": PASSWORD,
            },
        )
        assert response.status_code == 201, response.text

    return create


@pytest.fixture
def create_teacher(
    register: Callable[..., Awaitable[None]], operate: AccountsAction
) -> Callable[..., Awaitable[None]]:
    async def create(email: str, role: Role = Role.FACULTY) -> None:
        await register(email, role)
        account = await operate("find", email)
        await operate("approve", account.id, [role], None)

    return create
