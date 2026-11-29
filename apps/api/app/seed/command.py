"""The command line: guard, build, commit and report."""

import argparse
import asyncio
import os
import secrets
import sys

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app import seed
from app.core.config import get_settings
from app.modules import audit
from app.modules.academic_structure.models import Department
from app.seed.assemble import build_demo_data
from app.seed.builder import SeedBuilder
from app.seed.data.accounts import DEMO_ACCOUNTS, DEMO_DOMAIN
from app.seed.database import ensure_local, reset, sync_sequences


async def run(wipe: bool) -> None:
    settings = get_settings()
    ensure_local(settings)
    password = os.environ.get("DEMO_PASSWORD") or f"Demo-{secrets.token_hex(4)}-1"
    engine = create_async_engine(settings.database_url)
    async with async_sessionmaker(engine, expire_on_commit=False)() as db:
        if wipe:
            await reset(db)
        elif await db.scalar(select(func.count()).select_from(Department)):
            sys.exit("Research data already exists. Use --reset to replace it.")
        builder = SeedBuilder(db, settings)
        builder.root.mkdir(parents=True, exist_ok=True)
        await build_demo_data(builder, password)
        await db.flush()
        await sync_sequences(db)
        audit.record(db, "demo.seeded", details={"counts": builder.counts})
        await db.commit()
    await engine.dispose()
    report(builder.counts, password)


def report(counts: dict[str, int], password: str) -> None:
    print("Demo data added:")
    for name, count in sorted(counts.items()):
        print(f"  {name:22} {count}")
    lines = [
        f"  {handle}@{DEMO_DOMAIN:24} {role}" for handle, _, role, _ in DEMO_ACCOUNTS
    ]
    print("\nDemo sign-in accounts (codes are in var/dev-mail.log):")
    print("\n".join(lines))
    print(f"  password for all of them: {password}")


def main() -> None:
    parser = argparse.ArgumentParser(description=seed.__doc__)
    parser.add_argument("--reset", action="store_true")
    asyncio.run(run(parser.parse_args().reset))
