"""Demo sign-in accounts and faculty records."""

from dataclasses import dataclass, field

from sqlalchemy import select

from app.core.security import hash_password
from app.modules.authentication.models import AccountStatus, Role, RoleAssignment, User
from app.modules.faculty.models import FacultyProfile
from app.seed.builder import SeedBuilder
from app.seed.data.academics import DEPARTMENTS
from app.seed.data.accounts import DEMO_ACCOUNTS, DEMO_DOMAIN
from app.seed.data.names import DESIGNATIONS
from app.seed.reference import Reference

TEACHERS_PER_DEPARTMENT = 6


@dataclass(slots=True)
class People:
    # Teachers who can supervise, by department code.
    faculty: dict[str, list[FacultyProfile]] = field(
        default_factory=lambda: {code: [] for code in DEPARTMENTS}
    )
    # Profiles of the demo accounts, by address before the @.
    demo: dict[str, FacultyProfile] = field(default_factory=dict)
    external: FacultyProfile = field(init=False)


async def build_people(
    builder: SeedBuilder, reference: Reference, password: str
) -> People:
    people = People()
    await _demo_accounts(builder, reference, people, password)
    await _link_real_accounts(builder, reference)
    _other_teachers(builder, reference, people)
    people.external = builder.add(
        FacultyProfile(
            name="Prof. Mizanur Chowdhury (External)",
            email=f"external.examiner@{DEMO_DOMAIN}",
            designation="Professor",
            department_id=reference.departments["CSE"].id,
            is_external=True,
        )
    )
    await builder.db.flush()
    return people


async def _demo_accounts(
    builder: SeedBuilder, reference: Reference, people: People, password: str
) -> None:
    password_hash = await hash_password(password)
    for handle, name, role, code in DEMO_ACCOUNTS:
        email = f"{handle}@{DEMO_DOMAIN}"
        user = builder.add(
            User(
                name=name,
                email=email,
                password_hash=password_hash,
                status=AccountStatus.ACTIVE,
                proposed_role=role,
            )
        )
        await builder.db.flush()
        builder.add(RoleAssignment(user_id=user.id, role=role))
        profile = builder.add(
            FacultyProfile(
                user_id=user.id,
                name=name,
                email=email,
                designation="Professor" if "Prof" in name else "Associate Professor",
                department_id=reference.departments[code].id,
            )
        )
        people.demo[handle] = profile
        if role in (Role.FACULTY, Role.DEPARTMENT_COORDINATOR):
            people.faculty[code].append(profile)


async def _link_real_accounts(builder: SeedBuilder, reference: Reference) -> None:
    """Gives existing real accounts a profile so they appear as faculty."""
    real = await builder.db.scalars(
        select(User).where(~User.email.endswith(f"@{DEMO_DOMAIN}"))
    )
    for user in real:
        builder.add(
            FacultyProfile(
                user_id=user.id,
                name=user.name,
                email=user.email,
                designation="Professor",
                department_id=reference.departments["CSE"].id,
            )
        )


def _other_teachers(builder: SeedBuilder, reference: Reference, people: People) -> None:
    number = 0
    for code in DEPARTMENTS:
        while len(people.faculty[code]) < TEACHERS_PER_DEPARTMENT:
            number += 1
            people.faculty[code].append(
                builder.add(
                    FacultyProfile(
                        name=f"Dr. {builder.person()}",
                        email=f"teacher{number:02d}@{DEMO_DOMAIN}",
                        designation=DESIGNATIONS[number % 4],
                        department_id=reference.departments[code].id,
                    )
                )
            )
