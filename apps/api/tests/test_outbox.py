from datetime import UTC, datetime, timedelta

import httpx
from sqlalchemy import select

from app.infrastructure import outbox
from app.infrastructure.email import render_email
from tests.conftest import SECRET

MESSAGE = render_email("t@uni.edu", "Subject", ["Intro"], code="424242")


class Failing:
    def __init__(self, status: int) -> None:
        self.status = status

    async def send(self, message) -> None:
        request = httpx.Request("POST", "https://mail.invalid")
        raise httpx.HTTPStatusError(
            "failed", request=request, response=httpx.Response(self.status)
        )


async def queue(app, ttl=None):
    async with app.state.session_factory() as db:
        outbox.enqueue(db, SECRET, MESSAGE, ttl=ttl)
        await db.commit()


async def stored(app) -> outbox.OutboxMessage:
    async with app.state.session_factory() as db:
        return (await db.scalars(select(outbox.OutboxMessage))).one()


async def run(app, sender) -> bool:
    return await outbox.deliver_next(app.state.session_factory, sender, SECRET)


async def make_due(app):
    async with app.state.session_factory() as db:
        item = (await db.scalars(select(outbox.OutboxMessage))).one()
        item.next_attempt_at = datetime.now(UTC) - timedelta(seconds=1)
        await db.commit()


async def test_codes_are_encrypted_at_rest_and_erased_after_sending(app, inbox):
    await queue(app)
    assert "424242" not in (await stored(app)).payload

    await inbox.deliver()

    item = await stored(app)
    assert item.status == "SENT"
    assert item.payload is None
    assert "424242" in inbox.messages[0].text


async def test_a_temporary_failure_is_retried_later_then_gives_up(app):
    await queue(app)
    assert await run(app, Failing(503))
    first = await stored(app)
    assert (first.status, first.attempts) == ("PENDING", 1)
    assert not await run(app, Failing(503))  # waits for the backoff

    for _ in range(outbox.MAX_ATTEMPTS - 1):
        await make_due(app)
        await run(app, Failing(503))

    item = await stored(app)
    assert (item.status, item.payload, item.last_error) == ("FAILED", None, "HTTP 503")


async def test_a_permanent_rejection_is_not_retried(app):
    await queue(app)
    await run(app, Failing(401))

    assert (await stored(app)).status == "FAILED"


async def test_an_expired_code_is_never_sent(app, inbox):
    await queue(app, ttl=timedelta(seconds=-1))
    await inbox.deliver()

    assert inbox.messages == []
    assert (await stored(app)).status == "EXPIRED"
