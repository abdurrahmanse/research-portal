"""The safety guard and the statements that are not ordinary inserts."""

import sys

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.seed.data.accounts import DEMO_DOMAIN

RESEARCH_TABLES = (
    "departments, workflow_templates, students, faculty_profiles, committees, "
    "research_projects, case_events, academic_sessions"
)
# Starts the number sequences after the highest number already in use.
SYNC_SEQUENCES = """
SELECT setval('research_project_number', GREATEST(1, COALESCE(
         (SELECT max(right(code, 4)::int) FROM research_projects), 0))),
       setval('issued_document_number', GREATEST(1, COALESCE(
         (SELECT max(right(serial_no, 5)::int) FROM issued_documents), 0)))
"""


def ensure_local(settings: Settings) -> None:
    local = any(
        h in settings.database_url for h in ("@localhost", "@127.0.0.1", "//localhost")
    )
    if settings.is_production or not local:
        sys.exit("Refusing: demo data is only for a local development database.")


async def reset(db: AsyncSession) -> None:
    """Removes research data and demo accounts. Real accounts and audit stay."""
    # Needs table ownership: the append-only trigger is paused for this reset.
    await db.execute(text("ALTER TABLE case_events DISABLE TRIGGER USER"))
    await db.execute(text(f"TRUNCATE {RESEARCH_TABLES} CASCADE"))
    await db.execute(text("ALTER TABLE case_events ENABLE TRIGGER USER"))
    demo = f"%@{DEMO_DOMAIN}"
    for table in ("role_assignments", "user_sessions", "trusted_devices"):
        await db.execute(
            text(
                f"DELETE FROM {table} WHERE user_id IN "  # noqa: S608
                "(SELECT id FROM users WHERE email LIKE :demo)"
            ),
            {"demo": demo},
        )
    await db.execute(text("DELETE FROM users WHERE email LIKE :demo"), {"demo": demo})


async def sync_sequences(db: AsyncSession) -> None:
    await db.execute(text(SYNC_SEQUENCES))
