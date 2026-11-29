"""One regression test for each defect found by the site audit."""

import asyncio

from sqlalchemy import update

from app.modules.faculty.models import FacultyProfile
from tests.conftest import ADMIN
from tests.test_research_lifecycle import (  # noqa: F401  (fixture)
    V,
    decide,
    stages,
    upload,
    world,
)


async def submit(client, project, stage):
    return await client.post(f"{V}/projects/{project}/stages/{stage}/submission")


async def submitted_first_stage(clients, ids, who="supervisor"):
    first = (await stages(clients["admin"], ids["project"]))[0]
    await upload(clients["admin"], ids["project"])
    response = await submit(clients[who], ids["project"], first["id"])
    assert response.status_code == 204, response.text
    return first["id"]


async def make_supervisor(clients, ids, who, role="SUPERVISOR"):
    response = await clients["admin"].post(
        f"{V}/projects/{ids['project']}/supervisors",
        json={"faculty_id": ids[who], "role": role},
    )
    assert response.status_code == 204, response.text


async def move_to_cse(app, ids, email):
    async with app.state.session_factory() as db:
        await db.execute(
            update(FacultyProfile)
            .where(FacultyProfile.email == email)
            .values(department_id=ids["CSE"])
        )
        await db.commit()


async def add_student(admin, ids, number, name="Another Student"):
    response = await admin.post(
        f"{V}/students",
        json={
            "name": name,
            "student_no": number,
            "program_id": ids["CSE-program"],
            "session_id": ids["session"],
        },
    )
    assert response.status_code == 201, response.text
    return (await admin.get(f"{V}/students/{response.json()['id']}")).json()


# 1. Nobody decides on research they supervise.


async def test_a_coordinator_cannot_decide_on_research_they_supervise(world, app):
    clients, ids = world
    await move_to_cse(app, ids, "coordinator@uni.edu")
    for role in ("SUPERVISOR", "CO_SUPERVISOR"):
        if role == "CO_SUPERVISOR":
            await make_supervisor(clients, ids, "supervisor")
        await make_supervisor(clients, ids, "coordinator", role)
        stage = (await stages(clients["admin"], ids["project"]))[0]
        if stage["status"] == "OPEN":
            await submitted_first_stage(clients, ids, "coordinator")

        response = await decide(clients["coordinator"], ids, stage["id"])

        assert response.status_code == 403, role
        detail = await clients["coordinator"].get(f"{V}/projects/{ids['project']}")
        assert detail.json()["can_decide"] is False


async def test_a_privileged_supervisor_cannot_pass_their_own_thesis(world, app):
    clients, ids = world
    await move_to_cse(app, ids, "coordinator@uni.edu")
    await make_supervisor(clients, ids, "coordinator")

    response = await clients["coordinator"].put(
        f"{V}/theses",
        json={
            "project_id": ids["project"],
            "title": "A thesis marked by its own supervisor",
            "status": "PASSED",
        },
    )
    assert response.status_code == 403


# 2. A rejected stage has a way forward, with authority and a reason.


async def test_a_rejected_stage_can_be_reopened_by_the_department(world):
    clients, ids = world
    admin, project = clients["admin"], ids["project"]
    stage = await submitted_first_stage(clients, ids)
    assert (await decide(admin, ids, stage, "REJECTED")).status_code == 201
    url = f"{V}/projects/{project}/stages/{stage}/reopening"

    assert (await submit(clients["supervisor"], project, stage)).status_code == 409
    refused = await clients["supervisor"].post(url, json={"reason": "Please retry"})
    assert refused.status_code == 403
    assert (await admin.post(url, json={})).status_code == 422
    assert (await admin.post(url, json={"reason": "Appeal upheld"})).status_code == 204
    assert (await submit(clients["supervisor"], project, stage)).status_code == 204

    first = (await stages(admin, project))[0]
    assert (first["status"], first["attempt"]) == ("SUBMITTED", 2)
    timeline = (await admin.get(f"{V}/projects/{project}")).json()["timeline"]
    assert any("Appeal upheld" in event["message"] for event in timeline)
    # The rejection stays in the decision history.
    history = (await admin.get(f"{V}/reviews")).json()["items"]
    assert [d["outcome"] for d in history] == ["REJECTED"]


# 3. Parallel registrations get distinct codes.


async def test_parallel_registrations_all_succeed_with_unique_codes(world):
    clients, ids = world
    admin = clients["admin"]
    student = await add_student(admin, ids, "26CSE500")
    body = {
        "program_id": ids["CSE-program"],
        "enrollment_ids": [student["enrollments"][0]["id"]],
        "supervisor_id": ids["supervisor"],
    }

    responses = await asyncio.gather(
        *(
            admin.post(f"{V}/projects", json=body | {"title": f"Parallel study {n}"})
            for n in range(8)
        )
    )

    assert [r.status_code for r in responses] == [201] * 8
    codes = [p["code"] for p in (await admin.get(f"{V}/projects")).json()["items"]]
    assert len(codes) == len(set(codes)) == 9


# 4. A committee chair is told they may decide, and with which committee.


async def test_a_chair_is_offered_the_decision_for_their_committee(world):
    clients, ids = world
    admin, chair, project = clients["admin"], clients["chair"], ids["project"]
    committee = (
        await admin.post(
            f"{V}/committees",
            json={"name": "Board", "kind": "ACPC", "department_id": ids["CSE"]},
        )
    ).json()["id"]
    await admin.post(
        f"{V}/committees/{committee}/members",
        json={"faculty_id": ids["chair"], "role": "CHAIR"},
    )
    await admin.post(
        f"{V}/committees/{committee}/projects", json={"project_id": project}
    )
    stage = await submitted_first_stage(clients, ids)

    detail = (await chair.get(f"{V}/projects/{project}")).json()
    assert detail["can_decide"] is True
    assert detail["decision_committees"] == [committee]
    assert detail["decides_for_department"] is False
    response = await decide(chair, ids, stage, committee_id=committee)
    assert response.status_code == 201


# 6. Global search finds the same students as the student list.


async def test_search_finds_a_student_without_research(world, app):
    clients, ids = world
    await add_student(clients["admin"], ids, "26CSE777", "No Research Yet")

    for who, expected in [("admin", 1), ("office", 1), ("supervisor", 0)]:
        found = await clients[who].get(f"{V}/search", params={"q": "26CSE777"})
        listed = await clients[who].get(f"{V}/students", params={"q": "26CSE777"})
        assert len(found.json()["students"]) == expected, who
        assert len(listed.json()["items"]) == expected, who


# 7. Totals come from the database, not from the first page of a list.


async def test_report_totals_cover_every_visible_project(world):
    clients, ids = world
    admin = clients["admin"]
    student = await add_student(admin, ids, "26CSE600")
    for n in range(3):
        await admin.post(
            f"{V}/projects",
            json={
                "title": f"Report study number {n}",
                "program_id": ids["CSE-program"],
                "enrollment_ids": [student["enrollments"][0]["id"]],
                "supervisor_id": ids["supervisor"],
            },
        )

    data = (await admin.get(f"{V}/dashboard")).json()
    assert data["by_department"] == {"Department CSE": 4}
    assert data["by_program"] == {"BSC-CSE": 4}
    assert data["by_stage"] == {"Proposal": 4}
    empty = (await clients["outsider"].get(f"{V}/dashboard")).json()
    assert empty["by_department"] == {}


# 8. A person with two enrollments is one student.


async def test_a_student_with_two_enrollments_counts_once(world, app):
    clients, ids = world
    admin = clients["admin"]
    from app.modules.students.models import Enrollment

    async with app.state.session_factory() as db:
        second = Enrollment(
            student_id=ids["student"],
            program_id=ids["CSE-program"],
            session_id=ids["session"],
            student_no="27CSE001",
        )
        db.add(second)
        await db.commit()
    await admin.post(
        f"{V}/projects",
        json={
            "title": "The same person studies again",
            "program_id": ids["CSE-program"],
            "enrollment_ids": [str(second.id)],
            "supervisor_id": ids["supervisor"],
        },
    )

    assert (await admin.get(f"{V}/dashboard")).json()["students_total"] == 1


# 9. An invitation is emailed.


async def test_an_invitation_is_emailed_with_the_registration_address(world, inbox):
    clients, _ = world
    response = await clients["admin"].post(
        f"{ADMIN}/invitations", json={"email": "new.teacher@uni.edu"}
    )
    assert response.status_code == 201

    message = (await inbox.to("new.teacher@uni.edu"))[-1]
    assert message.subject.startswith("You are invited")
    assert "http://localhost:3001/auth/register" in message.text
