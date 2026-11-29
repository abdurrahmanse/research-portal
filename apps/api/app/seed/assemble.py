"""Builds the demo university in dependency order."""

from app.seed.builder import SeedBuilder
from app.seed.committees import build_committees
from app.seed.people import build_people
from app.seed.portfolio import build_portfolio
from app.seed.reference import build_reference
from app.seed.world import World


async def build_demo_data(builder: SeedBuilder, password: str) -> None:
    reference = await build_reference(builder)
    people = await build_people(builder, reference, password)
    boards = await build_committees(builder, reference, people)
    await build_portfolio(builder, World(reference, people, boards))
