"""The research lifecycle through the API: scope, workflow, decisions,
documents, certificates and public verification."""

import io
from datetime import date

import pytest
from sqlalchemy import select, text, update
from sqlalchemy.exc import DBAPIError

from app.modules.academic_structure.models import AcademicSession
from app.modules.authentication.models import Role
from app.modules.faculty.models import FacultyProfile
from app.modules.research.models import ResearchProject
from app.modules.workflow.models import StageDefinition, WorkflowTemplate
from tests.conftest import API, clear_redis
from tests.test_auth_flows import sign_in

V = "/api/v1"
PDF = b"%PDF-1.4 test file"


@pytest.fixture
async def world(app, new_browser, create_teacher, operate, inbox, tmp_path):
    """An administrator, two departments, and teachers with different reach."""
    app.state.settings.storage_dir = str(tmp_path)

    async def browser(email, role):
        await clear_redis(app, "rp-test:limit:*")
        await create_teacher(email, role)
        client = new_browser()
        assert (await sign_in(client, inbox, email)).status_code == 200
        return client

    admin = await browser("admin@uni.edu", Role.SUPER_ADMIN)

    async def post(path, body):
        response = await admin.post(V + path, json=body)
        assert response.status_code in (201, 204), (path, response.text)
        return response.json()["id"] if response.status_code == 201 else None

    ids = {}
    for code in ("CSE", "EEE"):
        ids[code] = await post(
            "/academic/departments", {"code": code, "name": f"Department {code}"}
        )
        ids[f"{code}-program"] = await post(
            "/academic/programs",
            {
                "department_id": ids[code],
                "code": f"BSC-{code}",
                "name": f"BSc in {code}",
                "level": "BACHELOR",
            },
        )
    async with app.state.session_factory() as db:
        session = AcademicSession(
            name="2026", starts_on=date(2026, 1, 1), ends_on=date(2026, 12, 31)
        )
        template = WorkflowTemplate(name="Test", level="BACHELOR", version=1)
        db.add_all([session, template])
        await db.flush()
        db.add_all(
            [
                StageDefinition(
                    template_id=template.id,
                    position=1,
                    name="Proposal",
                    stage_type="SUBMISSION",
                    required_document="PROPOSAL",
                ),
                StageDefinition(
                    template_id=template.id,
                    position=2,
                    name="Defense",
                    stage_type="EVALUATION",
                ),
            ]
        )
        await db.commit()
        ids["session"] = str(session.id)

    clients = {"admin": admin}
    for key, role, department in [
        ("supervisor", Role.FACULTY, "CSE"),
        ("outsider", Role.FACULTY, "CSE"),
        ("chair", Role.FACULTY, "CSE"),
        ("coordinator", Role.DEPARTMENT_COORDINATOR, "EEE"),
        ("office", Role.RESEARCH_OFFICE_STAFF, "CSE"),
    ]:
        email = f"{key}@uni.edu"
        clients[key] = await browser(email, role)
        account = await operate("find", email)
        async with app.state.session_factory() as db:
            profile = FacultyProfile(
                user_id=account.id,
                name=key.title(),
                email=email,
                designation="Lecturer",
                department_id=ids[department],
            )
            db.add(profile)
            await db.commit()
            ids[key] = str(profile.id)

    ids["student"] = await post(
        "/students",
        {
            "name": "Demo Student",
            "student_no": "26CSE001",
            "program_id": ids["CSE-program"],
            "session_id": ids["session"],
        },
    )
    student = (await admin.get(f"{V}/students/{ids['student']}")).json()
    ids["project"] = await post(
        "/projects",
        {
            "title": "A study used only by the tests",
            "program_id": ids["CSE-program"],
            "enrollment_ids": [student["enrollments"][0]["id"]],
            "supervisor_id": ids["supervisor"],
        },
    )
    return clients, ids


async def stages(client, project):
    return (await client.get(f"{V}/projects/{project}")).json()["stages"]


async def upload(client, project, content=PDF, name="proposal.pdf"):
    return await client.post(
        f"{V}/documents",
        data={"project_id": project, "kind": "PROPOSAL", "title": "Proposal"},
        files={"file": (name, io.BytesIO(content), "application/pdf")},
    )


async def decide(client, ids, stage_id, outcome="APPROVED", **extra):
    return await client.post(
        f"{V}/reviews",
        json={
            "project_id": ids["project"],
            "stage_id": stage_id,
            "outcome": outcome,
            "comment": "Reviewed for the test.",
            "decided_by": "Test committee",
            **extra,
        },
    )


async def test_people_see_only_research_within_their_scope(world):
    clients, ids = world
    detail = f"{V}/projects/{ids['project']}"

    assert (await clients["supervisor"].get(detail)).status_code == 200
    for outsider in ("outsider", "coordinator", "chair"):
        client = clients[outsider]
        assert (await client.get(detail)).status_code == 404, outsider
        for path in ("/projects", "/students", "/documents", "/reviews"):
            assert (await client.get(V + path)).json()["items"] == [], path
        found = (await client.get(f"{V}/search", params={"q": "26CSE"})).json()
        assert found == {"students": [], "projects": []}
        student = await client.get(f"{V}/students/{ids['student']}")
        assert student.status_code == 404
    found = await clients["supervisor"].get(f"{V}/search", params={"q": "26CSE"})
    assert found.json()["students"][0]["student_no"] == "26CSE001"


async def test_committee_membership_alone_gives_no_access(world):
    clients, ids = world
    admin, chair = clients["admin"], clients["chair"]
    committee = (
        await admin.post(
            f"{V}/committees",
            json={"name": "Review board", "kind": "ACPC", "department_id": ids["CSE"]},
        )
    ).json()["id"]
    await admin.post(
        f"{V}/committees/{committee}/members",
        json={"faculty_id": ids["chair"], "role": "CHAIR"},
    )
    assert (await chair.get(f"{V}/projects/{ids['project']}")).status_code == 404

    mandate = await admin.post(
        f"{V}/committees/{committee}/projects",
        json={"project_id": ids["project"]},
    )
    assert mandate.status_code == 204
    assert (await chair.get(f"{V}/projects/{ids['project']}")).status_code == 200


async def test_a_thesis_moves_through_the_workflow_to_a_certificate(world, app):
    clients, ids = world
    admin, supervisor = clients["admin"], clients["supervisor"]
    project = ids["project"]
    first, second = await stages(admin, project)
    submit = f"{V}/projects/{project}/stages/{first['id']}/submission"

    early = await supervisor.post(submit)
    assert "required proposal" in early.json()["error"]["message"]
    assert (await upload(supervisor, project)).status_code == 201
    assert (await supervisor.post(submit)).status_code == 204

    # A supervisor cannot approve their own student's work.
    assert (await decide(supervisor, ids, first["id"])).status_code == 403
    revision = await decide(admin, ids, first["id"], "REVISION_REQUIRED")
    assert revision.status_code == 201
    assert (await supervisor.post(submit)).status_code == 204
    assert (await decide(admin, ids, first["id"])).status_code == 201
    one, two = await stages(admin, project)
    assert (one["status"], one["attempt"], two["status"]) == ("APPROVED", 2, "OPEN")
    # A closed stage cannot be decided again.
    assert (await decide(admin, ids, first["id"])).status_code == 409

    request = {
        "project_id": project,
        "student_id": ids["student"],
        "kind": "COMPLETION_CERTIFICATE",
    }
    early = await clients["office"].post(f"{V}/certificates", json=request)
    assert early.status_code == 409

    await supervisor.post(f"{V}/projects/{project}/stages/{second['id']}/submission")
    assert (await decide(admin, ids, second["id"])).status_code == 201
    done = (await admin.get(f"{V}/projects/{project}")).json()
    assert done["status"] == "COMPLETED"
    history = (await admin.get(f"{V}/reviews")).json()["items"]
    assert len(history) == 3

    assert (await supervisor.post(f"{V}/certificates", json=request)).status_code == 403
    issued = await clients["office"].post(f"{V}/certificates", json=request)
    assert issued.status_code == 201
    again = await clients["office"].post(f"{V}/certificates", json=request)
    assert again.status_code == 409
    item = (await admin.get(f"{V}/certificates")).json()["items"][0]
    pdf = await admin.get(f"{V}/certificates/{item['id']}/pdf")
    assert pdf.content.startswith(b"%PDF-")

    async with app.state.session_factory() as db:
        await db.execute(update(ResearchProject).values(title="A renamed study"))
        await db.commit()
    stranger = await admin.get(f"{V}/public/verify/{item['verify_code']}")
    assert stranger.json()["valid"] is True
    assert stranger.json()["title"] == "A study used only by the tests"
    assert "student_no" not in stranger.json()

    revoked = await admin.post(
        f"{V}/certificates/{item['id']}/revocation", json={"reason": "Wrong name"}
    )
    assert revoked.status_code == 204
    check = await admin.get(f"{V}/public/verify/{item['verify_code']}")
    assert check.json()["valid"] is False


async def test_unverified_history_cannot_be_certified(world, app):
    clients, ids = world
    async with app.state.session_factory() as db:
        await db.execute(
            update(ResearchProject).values(
                status="COMPLETED", source="LEGACY", verified=False
            )
        )
        await db.commit()
    response = await clients["office"].post(
        f"{V}/certificates",
        json={
            "project_id": ids["project"],
            "student_id": ids["student"],
            "kind": "COMPLETION_CERTIFICATE",
        },
    )
    assert response.status_code == 409


async def test_uploads_are_checked_versioned_and_private(world):
    clients, ids = world
    supervisor = clients["supervisor"]
    project = ids["project"]
    for content, name in [(b"not a pdf", "a.pdf"), (PDF, "a.exe"), (b"", "a.pdf")]:
        response = await upload(supervisor, project, content, name)
        assert response.status_code == 422, name
    assert (await upload(clients["outsider"], project)).status_code == 404

    await upload(supervisor, project)
    await upload(supervisor, project, PDF + b" second")
    document = (await supervisor.get(f"{V}/documents")).json()["items"][0]
    assert [v["version_no"] for v in document["versions"]] == [2, 1]
    url = f"{V}/documents/versions/{document['versions'][1]['id']}/file"
    original = await supervisor.get(url)
    assert original.content == PDF
    assert original.headers["content-disposition"].startswith("attachment")
    assert (await clients["outsider"].get(url)).status_code == 404


async def test_reassigning_a_supervisor_keeps_history_and_moves_access(world):
    clients, ids = world
    admin = clients["admin"]
    detail = f"{V}/projects/{ids['project']}"
    response = await admin.post(
        f"{detail}/supervisors",
        json={"faculty_id": ids["outsider"], "role": "SUPERVISOR"},
    )
    assert response.status_code == 204
    supervision = (await admin.get(detail)).json()["supervision"]
    assert [s["ended_on"] is None for s in supervision] == [False, True]
    assert (await clients["outsider"].get(detail)).json()["can_edit"] is True
    assert (await clients["supervisor"].get(detail)).json()["can_edit"] is False


async def test_records_are_writable_only_by_those_in_charge(world):
    clients, ids = world
    body = {
        "project_id": ids["project"],
        "period": "Spring",
        "summary": "Progress made during the spring period.",
        "percent": 40,
    }
    ok = await clients["supervisor"].post(f"{V}/progress-reports", json=body)
    assert ok.status_code == 201
    for who in ("outsider", "coordinator"):
        response = await clients[who].post(f"{V}/progress-reports", json=body)
        assert response.status_code == 404, who
    assert (
        await clients["office"].post(f"{V}/progress-reports", json=body)
    ).status_code == 403
    passed = await clients["supervisor"].put(
        f"{V}/theses",
        json={
            "project_id": ids["project"],
            "title": "The thesis of this study",
            "status": "PASSED",
        },
    )
    assert passed.status_code == 403
    for who, expected in [("supervisor", 403), ("admin", 200)]:
        assert (await clients[who].get(f"{V}/audit-logs")).status_code == expected


async def test_dashboard_counts_only_visible_research(world):
    clients, _ = world
    mine = (await clients["supervisor"].get(f"{V}/dashboard")).json()
    other = (await clients["outsider"].get(f"{V}/dashboard")).json()

    assert (mine["projects_total"], mine["students_total"]) == (1, 1)
    assert (other["projects_total"], other["activity"]) == (0, [])


async def test_the_timeline_is_append_only(world, app):
    async with app.state.session_factory() as db:
        assert (await db.execute(select(text("count(*) from case_events")))).scalar()
        with pytest.raises(DBAPIError, match="append-only"):
            await db.execute(text("UPDATE case_events SET message = 'changed'"))


async def test_anonymous_requests_reach_nothing(client):
    for path in (
        "/projects",
        "/students",
        "/documents",
        "/dashboard",
        "/search?q=ab",
        "/faculty",
        "/certificates",
        "/audit-logs",
        "/reviews/pending",
        "/academic",
    ):
        assert (await client.get(V + path)).status_code == 401, path
    assert (await client.get(f"{API}/me")).status_code == 401
