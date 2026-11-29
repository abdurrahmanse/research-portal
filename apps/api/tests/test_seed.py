"""The demo seed must work on an empty database and again after a reset."""

from pathlib import Path

from fastapi import FastAPI
from sqlalchemy import func, select

from app.modules.academic_structure.models import AcademicSession
from app.modules.research.models import ResearchProject
from app.seed.assemble import build_demo_data
from app.seed.builder import SeedBuilder
from app.seed.database import reset


async def test_demo_data_can_be_replaced(app: FastAPI, tmp_path: Path) -> None:
    settings = app.state.settings.model_copy(update={"storage_dir": str(tmp_path)})

    async def seed(*, wipe: bool) -> tuple[int, int]:
        async with app.state.session_factory() as db:
            if wipe:
                await reset(db)
            await build_demo_data(SeedBuilder(db, settings), "demo-password-1")
            await db.commit()
            return (
                await db.scalar(select(func.count()).select_from(AcademicSession)),
                await db.scalar(select(func.count()).select_from(ResearchProject)),
            )

    first = await seed(wipe=False)
    assert await seed(wipe=True) == first
    assert min(first) > 0
