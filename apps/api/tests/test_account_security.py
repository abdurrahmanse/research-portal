"""Step 2: self-service account security, role changes, alerts and headers."""

from sqlalchemy import select

from app.modules.audit.models import AuditLog
from app.modules.authentication.models import Role, RoleAssignment
from tests.conftest import ADMIN, API, PASSWORD, clear_redis
from tests.test_auth_flows import sign_in

EMAIL = "teacher@uni.edu"
ADMIN_EMAIL = "admin@uni.edu"
NEW = "a-brand-new-pass-7"
ME = f"{API}/me"


async def signed_in(app, new_browser, inbox, email=EMAIL, **headers):
    await clear_redis(app, "rp-test:limit:*")
    await clear_redis(app, "rp-test:code:*cooldown")
    await clear_redis(app, "rp-test:code-sends:*")
    browser = new_browser()
    browser.headers.update(headers)
    assert (await sign_in(browser, inbox, email)).status_code == 200
    return browser


async def subjects(inbox, email=EMAIL):
    return [m.subject.split(" | ")[0] for m in await inbox.to(email)]


async def change(browser, current=PASSWORD, new=NEW):
    return await browser.post(
        f"{ME}/password", json={"current_password": current, "new_password": new}
    )


async def test_changing_the_password_keeps_only_this_session(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    here = await signed_in(app, new_browser, inbox)
    there = await signed_in(app, new_browser, inbox)

    assert (await change(here)).status_code == 204

    assert (await here.get(ME)).status_code == 200
    assert (await there.get(ME)).status_code == 401
    assert "Your password was changed" in await subjects(inbox)
    old = await new_browser().post(
        f"{API}/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert old.status_code == 401


async def test_the_current_password_is_required_and_guessing_is_limited(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    browser = await signed_in(app, new_browser, inbox)

    for _ in range(10):
        await clear_redis(app, "rp-test:limit:*")
        wrong = await change(browser, current="not-my-password-1")
        assert wrong.json()["error"]["code"] == "WRONG_PASSWORD"
    await clear_redis(app, "rp-test:limit:*")

    assert (await change(browser)).status_code == 429
    assert (await browser.get(ME)).status_code == 200


async def test_weak_or_unchanged_passwords_are_refused(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    browser = await signed_in(app, new_browser, inbox)

    assert (await change(browser, new="short1")).status_code == 422
    assert (await change(browser, new=PASSWORD)).status_code == 422


async def test_sessions_can_be_seen_and_ended_only_by_their_owner(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    await create_teacher("other@uni.edu")
    here = await signed_in(app, new_browser, inbox)
    there = await signed_in(app, new_browser, inbox, **{"user-agent": "Old laptop"})
    stranger = await signed_in(app, new_browser, inbox, "other@uni.edu")

    sessions = (await here.get(f"{ME}/sessions")).json()
    assert [s["current"] for s in sessions] == [False, True]
    target = sessions[0]
    assert target["user_agent"] == "Old laptop"
    assert "token" not in str(sessions).lower()

    foreign = await stranger.delete(f"{ME}/sessions/{target['id']}")
    assert foreign.status_code == 404
    assert (await there.get(ME)).status_code == 200
    assert (await here.delete(f"{ME}/sessions/{target['id']}")).status_code == 204
    assert (await there.get(ME)).status_code == 401


async def test_forgetting_a_device_brings_back_the_code_step(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    browser = new_browser()
    await sign_in(browser, inbox, EMAIL, trust=True)
    device = (await browser.get(f"{ME}/devices")).json()[0]

    assert (await browser.delete(f"{ME}/devices/{device['id']}")).status_code == 204

    await browser.post(f"{API}/logout")
    again = await browser.post(
        f"{API}/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert again.json() == {"status": "code_required"}


async def test_sign_out_everywhere(app, new_browser, create_teacher, inbox):
    await create_teacher(EMAIL)
    here = await signed_in(app, new_browser, inbox)
    there = await signed_in(app, new_browser, inbox)

    assert (await here.post(f"{ME}/sign-out-everywhere")).status_code == 204

    for browser in (here, there):
        assert (await browser.get(ME)).status_code == 401


async def test_users_can_rename_themselves_but_nothing_else(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    browser = await signed_in(app, new_browser, inbox)

    assert (await browser.patch(ME, json={"name": "Dr. New Name"})).status_code == 204
    sneaky = await browser.patch(ME, json={"name": "X Y", "roles": ["SUPER_ADMIN"]})

    assert sneaky.status_code == 422
    me = (await browser.get(ME)).json()
    assert (me["name"], me["roles"]) == ("Dr. New Name", ["FACULTY"])


async def test_an_alert_follows_a_sign_in_from_a_new_browser_only(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(EMAIL)
    alert = "New sign-in to your account"
    await signed_in(app, new_browser, inbox, **{"user-agent": "Office PC"})
    await signed_in(app, new_browser, inbox, **{"user-agent": "Office PC"})
    assert alert not in await subjects(inbox)

    await signed_in(app, new_browser, inbox, **{"user-agent": "Unknown phone"})
    assert (await subjects(inbox)).count(alert) == 1


async def test_changing_roles_keeps_history_and_signs_the_user_out(
    app, new_browser, create_teacher, inbox, operate
):
    await create_teacher(ADMIN_EMAIL, Role.SUPER_ADMIN)
    await create_teacher(EMAIL)
    admin = await signed_in(app, new_browser, inbox, ADMIN_EMAIL)
    teacher = await signed_in(app, new_browser, inbox)
    account = await operate("find", EMAIL)

    response = await admin.put(
        f"{ADMIN}/accounts/{account.id}/roles",
        json={"roles": ["DEPARTMENT_COORDINATOR"]},
    )

    assert response.json()["roles"] == ["DEPARTMENT_COORDINATOR"]
    assert (await teacher.get(ME)).status_code == 401
    assert "Your roles changed" in await subjects(inbox)
    async with app.state.session_factory() as db:
        rows = await db.scalars(
            select(RoleAssignment).where(RoleAssignment.user_id == account.id)
        )
        assert sorted((r.role, r.revoked_at is None) for r in rows) == [
            ("DEPARTMENT_COORDINATOR", True),
            ("FACULTY", False),
        ]
        log = await db.scalar(
            select(AuditLog).where(AuditLog.action == "user.roles_changed")
        )
        assert log.details["before"] == ["FACULTY"]


async def test_role_changes_are_guarded(
    app, new_browser, create_teacher, inbox, operate
):
    await create_teacher(ADMIN_EMAIL, Role.SUPER_ADMIN)
    await create_teacher(EMAIL, Role.RESEARCH_ADMINISTRATOR)
    admin = await signed_in(app, new_browser, inbox, ADMIN_EMAIL)
    other = await signed_in(app, new_browser, inbox)
    mine = await operate("find", ADMIN_EMAIL)
    body = {"roles": ["FACULTY"]}

    own = await admin.put(f"{ADMIN}/accounts/{mine.id}/roles", json=body)
    forbidden = await other.put(f"{ADMIN}/accounts/{mine.id}/roles", json=body)
    empty = await admin.put(f"{ADMIN}/accounts/{mine.id}/roles", json={"roles": []})
    assert (own.status_code, forbidden.status_code, empty.status_code) == (
        409,
        403,
        422,
    )

    try:
        await operate("change_roles", mine.id, [Role.FACULTY], None)
    except Exception as error:
        assert "last active Super Admin" in str(error)
    else:
        raise AssertionError("removed the last Super Admin")


async def test_delivery_status_shows_no_message_content(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(ADMIN_EMAIL, Role.SUPER_ADMIN)
    admin = await signed_in(app, new_browser, inbox, ADMIN_EMAIL)
    code = await inbox.code(ADMIN_EMAIL)

    response = await admin.get(f"{ADMIN}/email-deliveries")

    first = response.json()[0]
    assert set(first) == {
        "id",
        "recipient",
        "subject",
        "status",
        "attempts",
        "last_error",
        "created_at",
    }
    assert code not in response.text


async def test_api_responses_carry_security_headers(client):
    headers = (await client.get("/api/v1/health")).headers

    assert headers["x-frame-options"] == "DENY"
    assert headers["content-security-policy"].startswith("default-src 'none'")
    assert headers["referrer-policy"] == "no-referrer"
