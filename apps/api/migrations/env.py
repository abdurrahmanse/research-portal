import asyncio

from alembic import context
from sqlalchemy import Connection, pool
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import get_settings

# Importing each module's models registers its tables for autogenerate.
from app.infrastructure import outbox  # noqa: F401
from app.infrastructure.database import Base
from app.modules.academic_structure import models as academic_structure_models  # noqa: F401
from app.modules.audit import models as audit_models  # noqa: F401
from app.modules.authentication import models as auth_models  # noqa: F401
from app.modules.certificates import models as certificates_models  # noqa: F401
from app.modules.committees import models as committees_models  # noqa: F401
from app.modules.documents import models as documents_models  # noqa: F401
from app.modules.faculty import models as faculty_models  # noqa: F401
from app.modules.presentations import models as presentations_models  # noqa: F401
from app.modules.progress import models as progress_models  # noqa: F401
from app.modules.proposals import models as proposals_models  # noqa: F401
from app.modules.publications import models as publications_models  # noqa: F401
from app.modules.research import models as research_models  # noqa: F401
from app.modules.reviews import models as reviews_models  # noqa: F401
from app.modules.students import models as students_models  # noqa: F401
from app.modules.supervisors import models as supervisors_models  # noqa: F401
from app.modules.thesis import models as thesis_models  # noqa: F401
from app.modules.workflow import models as workflow_models  # noqa: F401

config = context.config


def _url() -> str:
    return config.get_main_option("sqlalchemy.url") or get_settings().database_url


def _migrate(connection: Connection) -> None:
    context.configure(
        connection=connection, target_metadata=Base.metadata, compare_type=True
    )
    with context.begin_transaction():
        context.run_migrations()


async def _run() -> None:
    engine = create_async_engine(_url(), poolclass=pool.NullPool)
    async with engine.connect() as connection:
        await connection.run_sync(_migrate)
    await engine.dispose()


asyncio.run(_run())
