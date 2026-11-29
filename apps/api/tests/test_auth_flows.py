import asyncio

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

from app.modules.audit.models import AuditLog
from app.modules.authentication.models import AccountStatus, Role, User
from tests.conftest import API, PASSWORD, clear_redis

EMAIL = "teacher@uni.edu"


def wrong(code: str) -> str:
    return f"{(int(code) + 1) % 1_000_000:06d}"


def registration(code: str, email: str = EMAIL, **extra):
    return {
        "email": email,
        "code": code,
        "name": "Test Teacher",
        "password": PASSWORD,
        **extra,
    }


async def sign_in(client, inbox, email=EMAIL, password=PASSWORD, trust=False):
    first = await client.post(
        f"{API}/login", json={"email": email, "password": password}
    )
    if first.json().get("status") != "code_required":
        return first
    return await client.post(
        f"{API}/login/verify",
        json={"code": await inbox.code(email), "trust_device": trust},
    )


async def find_user(app, email=EMAIL):
    async with app.state.session_factory() as db:
        return await db.scalar(select(User).where(User.email == email))


# Registration


async def test_uninvited_email_gets_the_same_answer_but_no_code(client, invite, inbox):
    await invite(EMAIL)
    invited = await client.post(f"{API}/register/code", json={"email": EMAIL})
    student = await client.post(
        f"{API}/register/code", json={"email": "student@uni.edu"}
    )

    assert invited.status_code == student.status_code == 202
    assert invited.json() == student.json()
    assert await inbox.to("student@uni.edu") == []
    assert len(await inbox.to(EMAIL)) == 1


async def test_uninvited_email_cannot_register(app, client):
    response = await client.post(f"{API}/register", json=registration("123456"))

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_CODE"
    assert await find_user(app) is None


async def test_no_account_exists_before_the_code_is_verified(
    app, client, invite, inbox
):
    await invite(EMAIL, Role.DEPARTMENT_COORDINATOR)
    await client.post(f"{API}/register/code", json={"email": EMAIL})
    assert await find_user(app) is None

    bad = await client.post(
        f"{API}/register", json=registration(wrong(await inbox.code(EMAIL)))
    )
    assert bad.status_code == 400
    assert await find_user(app) is None

    good = await client.post(
        f"{API}/register", json=registration(await inbox.code(EMAIL))
    )
    assert good.status_code == 201
    assert "set-cookie" not in good.headers  # registration does not sign in
    user = await find_user(app)
    assert user.status == AccountStatus.PENDING_APPROVAL
    assert user.proposed_role == Role.DEPARTMENT_COORDINATOR
    assert user.password_hash.startswith("$argon2id$")


async def test_a_client_cannot_choose_a_role(app, client, invite, inbox):
    await invite(EMAIL)
    await client.post(f"{API}/register/code", json={"email": EMAIL})
    response = await client.post(
        f"{API}/register",
        json=registration(await inbox.code(EMAIL), role="SUPER_ADMIN"),
    )

    assert response.status_code == 422
    assert await find_user(app) is None


async def test_validation_errors_never_echo_secrets(client):
    response = await client.post(
        f"{API}/register",
        json=registration("123456", password="secretpw"),
    )

    assert response.status_code == 422
    assert "secretpw" not in response.text


async def test_a_code_stops_working_after_five_wrong_guesses(client, invite, inbox):
    await invite(EMAIL)
    await client.post(f"{API}/register/code", json={"email": EMAIL})
    code = await inbox.code(EMAIL)
    for _ in range(5):
        await client.post(f"{API}/register", json=registration(wrong(code)))

    response = await client.post(f"{API}/register", json=registration(code))
    assert response.status_code == 400


async def test_one_invitation_creates_one_account_under_parallel_requests(
    app, client, invite, inbox
):
    await invite(EMAIL)
    await client.post(f"{API}/register/code", json={"email": EMAIL})
    body = registration(await inbox.code(EMAIL))

    responses = await asyncio.gather(
        *(client.post(f"{API}/register", json=body) for _ in range(4))
    )

    assert sorted(r.status_code for r in responses) == [201, 400, 400, 400]
    async with app.state.session_factory() as db:
        assert len((await db.scalars(select(User))).all()) == 1


async def test_a_revoked_invitation_voids_an_issued_code(
    client, invite, operate, inbox
):
    await invite(EMAIL)
    await client.post(f"{API}/register/code", json={"email": EMAIL})
    await operate("revoke_by_email", EMAIL)

    response = await client.post(
        f"{API}/register", json=registration(await inbox.code(EMAIL))
    )
    assert response.status_code == 400


# Sign-in


async def test_password_alone_gives_no_session(client, create_teacher, inbox):
    await create_teacher(EMAIL)
    first = await client.post(
        f"{API}/login", json={"email": EMAIL, "password": PASSWORD}
    )

    assert first.json() == {"status": "code_required"}
    assert (await client.get(f"{API}/me")).status_code == 401

    bad = await client.post(
        f"{API}/login/verify", json={"code": wrong(await inbox.code(EMAIL))}
    )
    assert bad.status_code == 400
    assert (await client.get(f"{API}/me")).status_code == 401

    good = await client.post(
        f"{API}/login/verify", json={"code": await inbox.code(EMAIL)}
    )
    assert good.status_code == 200
    me = await client.get(f"{API}/me")
    assert me.json()["email"] == EMAIL
    assert "password_hash" not in me.json()


async def test_cookies_are_http_only_and_same_site(client, create_teacher, inbox):
    await create_teacher(EMAIL)
    response = await sign_in(client, inbox)

    session = next(
        c
        for c in response.headers.get_list("set-cookie")
        if c.startswith("rp_session=")
    ).lower()
    assert "httponly" in session
    assert "samesite=lax" in session


async def test_a_code_works_only_in_the_browser_that_asked(
    new_browser, create_teacher, client, inbox
):
    await create_teacher(EMAIL)
    await client.post(f"{API}/login", json={"email": EMAIL, "password": PASSWORD})

    thief = await new_browser().post(
        f"{API}/login/verify", json={"code": await inbox.code(EMAIL)}
    )
    assert thief.status_code == 401


async def test_unknown_email_and_wrong_password_look_identical(client, create_teacher):
    await create_teacher(EMAIL)
    unknown = await client.post(
        f"{API}/login", json={"email": "ghost@uni.edu", "password": PASSWORD}
    )
    mistake = await client.post(
        f"{API}/login", json={"email": EMAIL, "password": "wrong-pass-99"}
    )

    assert unknown.status_code == mistake.status_code == 401
    assert unknown.json() == mistake.json()


async def test_trusted_device_skips_the_code_only_there(
    new_browser, create_teacher, client, inbox
):
    await create_teacher(EMAIL)
    await sign_in(client, inbox, trust=True)
    assert (await client.post(f"{API}/logout")).status_code == 204
    assert (await client.get(f"{API}/me")).status_code == 401

    body = {"email": EMAIL, "password": PASSWORD}
    again = await client.post(f"{API}/login", json=body)
    elsewhere = await new_browser().post(f"{API}/login", json=body)

    assert again.json() == {"status": "signed_in"}
    assert elsewhere.json() == {"status": "code_required"}


async def test_a_copied_session_cookie_dies_at_sign_out(
    new_browser, create_teacher, client, inbox
):
    await create_teacher(EMAIL)
    await sign_in(client, inbox)
    stolen = client.cookies["rp_session"]
    await client.post(f"{API}/logout")

    other = new_browser()
    other.cookies.set("rp_session", stolen)
    assert (await other.get(f"{API}/me")).status_code == 401


# Password reset


async def test_reset_ends_sessions_trusted_devices_and_pending_sign_ins(
    new_browser, create_teacher, client, inbox
):
    await create_teacher(EMAIL)
    await sign_in(client, inbox, trust=True)
    pending = new_browser()
    await pending.post(f"{API}/login", json={"email": EMAIL, "password": PASSWORD})
    pending_code = await inbox.code(EMAIL)

    other = new_browser()
    await other.post(f"{API}/password/code", json={"email": EMAIL})
    done = await other.post(
        f"{API}/password/reset",
        json={
            "email": EMAIL,
            "code": await inbox.code(EMAIL),
            "password": "a-brand-new-pass-7",
        },
    )

    assert done.status_code == 200
    assert (await client.get(f"{API}/me")).status_code == 401
    stale = await pending.post(f"{API}/login/verify", json={"code": pending_code})
    assert stale.status_code == 401
    old = await new_browser().post(
        f"{API}/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert old.status_code == 401
    fresh = await client.post(
        f"{API}/login", json={"email": EMAIL, "password": "a-brand-new-pass-7"}
    )
    assert fresh.json() == {"status": "code_required"}


async def test_reset_sends_nothing_for_an_unknown_email(client, inbox):
    response = await client.post(f"{API}/password/code", json={"email": "no@uni.edu"})

    assert response.status_code == 202
    await inbox.deliver()
    assert inbox.messages == []


# Account control and abuse limits


async def test_suspension_ends_access_immediately(
    client, create_teacher, operate, inbox
):
    await create_teacher(EMAIL)
    await sign_in(client, inbox)
    account = await operate("find", EMAIL)
    await operate("suspend", account.id, None)

    assert (await client.get(f"{API}/me")).status_code == 401
    response = await client.post(
        f"{API}/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert response.json()["error"]["code"] == "ACCOUNT_SUSPENDED"


async def test_requests_from_one_address_are_limited(client):
    statuses = [
        (await client.post(f"{API}/password/code", json={"email": EMAIL})).status_code
        for _ in range(6)
    ]

    assert statuses == [202] * 5 + [429]


async def test_wrong_passwords_lock_the_account_for_a_while(
    app, client, create_teacher
):
    await create_teacher(EMAIL)
    for attempt in range(10):
        if attempt % 5 == 0:  # reset only the per-address limit
            await clear_redis(app, "rp-test:limit:*")
        await client.post(
            f"{API}/login", json={"email": EMAIL, "password": "wrong-pass-99"}
        )
    await clear_redis(app, "rp-test:limit:*")

    response = await client.post(
        f"{API}/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert response.status_code == 429
    assert int(response.headers["retry-after"]) > 0


async def test_one_address_receives_a_limited_number_of_codes(
    app, client, create_teacher, inbox
):
    await create_teacher(EMAIL)  # uses one of the five sends
    for _ in range(8):
        await clear_redis(app, "rp-test:limit:*")
        await clear_redis(app, "rp-test:code:*cooldown")
        await client.post(f"{API}/password/code", json={"email": EMAIL})

    codes = [m for m in await inbox.to(EMAIL) if "code" in m.text.lower()]
    assert len(codes) == 5


async def test_the_server_enforces_the_resend_cooldown(app, client, invite, inbox):
    await invite(EMAIL)
    for _ in range(3):
        await client.post(f"{API}/register/code", json={"email": EMAIL})
    assert len(await inbox.to(EMAIL)) == 1

    await clear_redis(app, "rp-test:code:*cooldown")
    await client.post(f"{API}/register/code", json={"email": EMAIL})
    assert len(await inbox.to(EMAIL)) == 2


@pytest.mark.parametrize("origin", [None, "https://evil.example"])
async def test_writes_from_another_origin_are_rejected(client, origin):
    del client.headers["origin"]
    headers = {"origin": origin} if origin else {}
    response = await client.post(f"{API}/logout", headers=headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BAD_ORIGIN"


# Audit log


async def test_events_are_recorded(app, client, create_teacher, inbox):
    await create_teacher(EMAIL)
    await sign_in(client, inbox, password="wrong-pass-99")
    await sign_in(client, inbox)
    await client.post(f"{API}/logout")

    async with app.state.session_factory() as db:
        actions = set(await db.scalars(select(AuditLog.action)))
    assert {
        "invitation.created",
        "user.registered",
        "auth.sign_in_failed",
        "auth.signed_in",
        "auth.signed_out",
    } <= actions


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE audit_logs SET action = 'changed'",
        "DELETE FROM audit_logs",
        "TRUNCATE audit_logs",
    ],
)
async def test_audit_log_is_append_only(app, invite, statement):
    await invite(EMAIL)
    async with app.state.session_factory() as db:
        with pytest.raises(DBAPIError, match="append-only"):
            await db.execute(text(statement))
