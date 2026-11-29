"""What earlier steps built, as later steps need it."""

from dataclasses import dataclass

from app.seed.committees import Boards
from app.seed.people import People
from app.seed.reference import Reference


@dataclass(frozen=True, slots=True)
class World:
    reference: Reference
    people: People
    boards: Boards
