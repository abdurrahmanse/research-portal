"""The committees of each department, with their members."""

from datetime import date

from app.modules.committees.models import Committee, CommitteeMember
from app.modules.faculty.models import FacultyProfile
from app.seed.builder import SeedBuilder
from app.seed.people import People
from app.seed.reference import Reference

# A committee and the membership snapshot stored with its decisions.
Board = tuple[Committee, list[dict[str, str]]]
# department code -> committee kind -> board
Boards = dict[str, dict[str, Board]]

KINDS = ("ACPC", "RAC", "Examination Board")


def _role(index: int) -> str:
    return "CHAIR" if index == 0 else "MEMBER"


def _members(
    builder: SeedBuilder, people: People, code: str, kind: str
) -> list[FacultyProfile]:
    """The first member chairs the committee."""
    members = builder.rng.sample(people.faculty[code], 4)
    if code == "CSE":
        chair = people.demo["chair.cse"]
        members = [chair, *[m for m in members if m is not chair][:3]]
    if kind == "Examination Board":
        members.append(people.external)
    return members


async def build_committees(
    builder: SeedBuilder, reference: Reference, people: People
) -> Boards:
    boards: Boards = {}
    start = date(builder.today.year - 3, 1, 1)
    for code, department in reference.departments.items():
        boards[code] = {}
        for kind in KINDS:
            committee = builder.add(
                Committee(name=f"{code} {kind}", kind=kind, department_id=department.id)
            )
            await builder.db.flush()
            members = _members(builder, people, code, kind)
            for index, member in enumerate(members):
                builder.add(
                    CommitteeMember(
                        committee_id=committee.id,
                        faculty_id=member.id,
                        role=_role(index),
                        started_on=start,
                    )
                )
            roster = [{"name": m.name, "role": _role(i)} for i, m in enumerate(members)]
            boards[code][kind] = (committee, roster)
    await builder.db.flush()
    return boards
