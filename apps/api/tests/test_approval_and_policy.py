import asyncio
import uuid

from sqlalchemy import select

from app.core.errors import AppError
from app.modules.authentication import policies
from app.modules.authentication.models import Role, RoleAssignment
from tests.conftest import ADMIN, API, PASSWORD, clear_redis
from tests.test_auth_flows import sign_in

ADMIN_EMAIL = "admin@uni.edu"
EMAIL = "teacher@uni.edu"
LOGIN = {"email": EMAIL, "password": PASSWORD}


async def admin_browser(new_browser, create_teacher, inbox, email=ADMIN_EMAIL):
    await create_teacher(email, Role.SUPER_ADMIN)
    browser = new_browser()
    assert (await sign_in(browser, inbox, email)).status_code == 200
    return browser


async def pending_id(admin) -> str:
    page = await admin.get(f"{ADMIN}/accounts", params={"status": "PENDING_APPROVAL"})
    return page.json()["items"][0]["id"]


async def test_a_registered_account_cannot_sign_in_before_approval(
    client, register, inbox
):
    await register(EMAIL)
    response = await client.post(f"{API}/login", json=LOGIN)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "ACCOUNT_PENDING"
    assert "set-cookie" not in response.headers


async def test_pending_state_is_hidden_without_the_password(client, register):
    await register(EMAIL)
    response = await client.post(
        f"{API}/login", json={"email": EMAIL, "password": "wrong-pass-99"}
    )

    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


async def test_approval_grants_the_chosen_roles_and_sends_a_notice(
    new_browser, create_teacher, register, inbox
):
    admin = await admin_browser(new_browser, create_teacher, inbox)
    await register(EMAIL)
    account_id = await pending_id(admin)

    response = await admin.post(
        f"{ADMIN}/accounts/{account_id}/approval",
        json={"roles": ["FACULTY", "DEPARTMENT_COORDINATOR"]},
    )

    assert response.json()["status"] == "ACTIVE"
    assert response.json()["roles"] == ["DEPARTMENT_COORDINATOR", "FACULTY"]
    assert "approved" in (await inbox.to(EMAIL))[-1].subject
    teacher = new_browser()
    await sign_in(teacher, inbox, EMAIL)
    me = (await teacher.get(f"{API}/me")).json()
    assert "accounts:approve" not in me["permissions"]
    assert "research:manage" in me["permissions"]


async def test_rejection_blocks_sign_in(
    new_browser, create_teacher, register, inbox, client
):
    admin = await admin_browser(new_browser, create_teacher, inbox)
    await register(EMAIL)
    await admin.post(f"{ADMIN}/accounts/{await pending_id(admin)}/rejection")

    response = await client.post(f"{API}/login", json=LOGIN)
    assert response.json()["error"]["code"] == "ACCOUNT_REJECTED"


async def test_only_permitted_users_reach_administration(
    new_browser, create_teacher, inbox, client
):
    anonymous = await client.get(f"{ADMIN}/accounts")
    await create_teacher(EMAIL, Role.RESEARCH_ADMINISTRATOR)
    teacher = new_browser()
    await sign_in(teacher, inbox, EMAIL)
    someone = uuid.uuid4()

    assert anonymous.status_code == 401
    for method, path, body in [
        ("GET", "/accounts", None),
        ("GET", "/invitations", None),
        ("POST", "/invitations", {"email": "x@uni.edu"}),
        ("POST", f"/accounts/{someone}/approval", {"roles": ["SUPER_ADMIN"]}),
        ("POST", f"/accounts/{someone}/rejection", None),
        ("POST", f"/accounts/{someone}/suspension", None),
        ("DELETE", f"/accounts/{someone}/suspension", None),
        ("DELETE", f"/invitations/{someone}", None),
    ]:
        response = await teacher.request(method, ADMIN + path, json=body)
        assert response.status_code == 403, path


async def test_admins_cannot_change_their_own_account(
    new_browser, create_teacher, inbox, operate
):
    admin = await admin_browser(new_browser, create_teacher, inbox)
    me = await operate("find", ADMIN_EMAIL)

    response = await admin.post(f"{ADMIN}/accounts/{me.id}/suspension")
    assert response.status_code == 409


async def test_the_last_super_admin_cannot_be_suspended(create_teacher, operate):
    await create_teacher(ADMIN_EMAIL, Role.SUPER_ADMIN)
    account = await operate("find", ADMIN_EMAIL)

    try:
        await operate("suspend", account.id, None)
    except AppError as error:
        assert error.status_code == 409
    else:
        raise AssertionError("suspended the last Super Admin")


async def test_two_admins_cannot_suspend_each_other_at_once(
    new_browser, create_teacher, inbox, operate
):
    first = await admin_browser(new_browser, create_teacher, inbox)
    second = await admin_browser(new_browser, create_teacher, inbox, "two@uni.edu")
    a = await operate("find", ADMIN_EMAIL)
    b = await operate("find", "two@uni.edu")

    responses = await asyncio.gather(
        first.post(f"{ADMIN}/accounts/{b.id}/suspension"),
        second.post(f"{ADMIN}/accounts/{a.id}/suspension"),
    )

    assert [r.status_code for r in responses].count(200) == 1


async def test_reactivation_restores_access_and_keeps_role_history(
    new_browser, create_teacher, inbox, operate, app
):
    admin = await admin_browser(new_browser, create_teacher, inbox)
    await create_teacher(EMAIL)
    account = await operate("find", EMAIL)
    await admin.post(f"{ADMIN}/accounts/{account.id}/suspension")
    response = await admin.delete(f"{ADMIN}/accounts/{account.id}/suspension")

    assert response.json()["roles"] == ["FACULTY"]
    async with app.state.session_factory() as db:
        rows = await db.scalars(
            select(RoleAssignment).where(RoleAssignment.user_id == account.id)
        )
        assert [row.revoked_at for row in rows] == [None]


async def test_invitations_can_be_managed_and_paged(
    new_browser, create_teacher, inbox, app
):
    admin = await admin_browser(new_browser, create_teacher, inbox)
    for number in range(3):
        created = await admin.post(
            f"{ADMIN}/invitations", json={"email": f"new{number}@uni.edu"}
        )
        assert created.status_code == 201

    first = (await admin.get(f"{ADMIN}/invitations", params={"limit": 2})).json()
    rest = (
        await admin.get(
            f"{ADMIN}/invitations",
            params={"limit": 2, "cursor": first["next_cursor"]},
        )
    ).json()
    emails = [i["email"] for i in first["items"] + rest["items"]]
    assert emails[:3] == ["new2@uni.edu", "new1@uni.edu", "new0@uni.edu"]
    assert len(emails) == len(set(emails)) == 4

    revoked = await admin.delete(f"{ADMIN}/invitations/{first['items'][0]['id']}")
    assert revoked.status_code == 204
    bad = await admin.get(f"{ADMIN}/invitations", params={"cursor": "nonsense"})
    assert bad.status_code == 422


async def test_privileged_accounts_cannot_skip_the_code(
    app, new_browser, create_teacher, inbox
):
    await create_teacher(ADMIN_EMAIL, Role.SUPER_ADMIN)
    browser = new_browser()
    response = await sign_in(browser, inbox, ADMIN_EMAIL, trust=True)
    max_age = f"max-age={int(policies.PRIVILEGED_SESSION_TTL.total_seconds())}"
    cookies = " ".join(response.headers.get_list("set-cookie")).lower()

    assert max_age in cookies
    assert "rp_trusted_device" not in cookies
    await clear_redis(app, "rp-test:code:*cooldown")
    again = await browser.post(
        f"{API}/login", json={"email": ADMIN_EMAIL, "password": PASSWORD}
    )
    assert again.json() == {"status": "code_required"}


async def test_a_new_sign_in_replaces_the_browsers_old_session(
    new_browser, create_teacher, inbox, app
):
    await create_teacher(EMAIL)
    browser = new_browser()
    await sign_in(browser, inbox, EMAIL)
    old = browser.cookies["rp_session"]
    await clear_redis(app, "rp-test:code:*cooldown")
    await sign_in(browser, inbox, EMAIL)

    other = new_browser()
    other.cookies.set("rp_session", old)
    assert (await other.get(f"{API}/me")).status_code == 401
