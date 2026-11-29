import json

import httpx
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.infrastructure.email import BrevoEmailSender, render_email

BASE = {
    "_env_file": None,
    "database_url": "postgresql+asyncpg://localhost/x",
    "redis_url": "redis://localhost:6379/0",
    "app_url": "https://research.uni.edu",
    "secret_key": "s" * 40,
}
BREVO = {"brevo_api_key": "test-key", "email_from_address": "no-reply@uni.edu"}


async def test_brevo_request_shape():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(201, json={})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        sender = BrevoEmailSender(Settings(**BASE, **BREVO), client)
        await sender.send(
            render_email("t@uni.edu", "Subject", ["Intro"], code="123456")
        )

    request = seen[0]
    assert str(request.url) == "https://api.brevo.com/v3/smtp/email"
    assert request.headers["api-key"] == "test-key"
    body = json.loads(request.content)
    assert body["to"] == [{"email": "t@uni.edu"}]
    assert "123456" in body["textContent"]


def test_templates_escape_untrusted_text():
    message = render_email("t@uni.edu", "S", ["<script>x</script>"])

    assert "<script>" not in message.html


@pytest.mark.parametrize(
    "changes",
    [
        {"environment": "production", "email_driver": "console"},
        {"environment": "production", "email_driver": "file", "email_file_path": "x"},
        {"email_driver": "file"},
        {"email_driver": "brevo"},
        {"secret_key": "too-short"},
    ],
)
def test_unsafe_settings_are_rejected(changes):
    with pytest.raises(ValidationError) as caught:
        Settings(**{**BASE, **changes})
    assert "too-short" not in str(caught.value)
