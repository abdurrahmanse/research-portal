"""Email adapters. Modules queue messages through the outbox, never send directly."""

import asyncio
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

import httpx
from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape

from app.core.config import Settings

BREVO_ENDPOINT = "https://api.brevo.com/v3/smtp/email"
_templates = Environment(
    loader=PackageLoader("app", "templates/email"),
    autoescape=select_autoescape(["html", "j2"]),
    undefined=StrictUndefined,
)


@dataclass(frozen=True, slots=True)
class EmailMessage:
    to: str
    subject: str
    text: str
    html: str


class EmailSender(Protocol):
    async def send(self, message: EmailMessage) -> None: ...


class ConsoleEmailSender:
    """Development only. Settings refuse this driver in production.

    Prints each message and keeps a copy in a local, git-ignored log file.
    """

    def __init__(self, log_path: Path | None = None) -> None:
        self._log_path = log_path

    async def send(self, message: EmailMessage) -> None:
        entry = (
            f"\n[dev email] To: {message.to}\nSubject: {message.subject}\n"
            f"{message.text}\n"
        )
        print(entry, flush=True)
        if self._log_path:
            await asyncio.to_thread(self._append, entry)

    def _append(self, entry: str) -> None:
        assert self._log_path is not None  # noqa: S101
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        with self._log_path.open("a", encoding="utf-8") as file:
            file.write(entry)


class FileEmailSender:
    """Automated tests only: one JSON object per line."""

    def __init__(self, path: str) -> None:
        self._path = Path(path)

    async def send(self, message: EmailMessage) -> None:
        await asyncio.to_thread(self._append, json.dumps(asdict(message)))

    def _append(self, line: str) -> None:
        with self._path.open("a", encoding="utf-8") as file:
            file.write(line + "\n")


class BrevoEmailSender:
    def __init__(self, settings: Settings, client: httpx.AsyncClient) -> None:
        self._settings = settings
        self._client = client

    async def send(self, message: EmailMessage) -> None:
        response = await self._client.post(
            BREVO_ENDPOINT,
            headers={"api-key": self._settings.brevo_api_key.get_secret_value()},
            json={
                "sender": {
                    "email": self._settings.email_from_address,
                    "name": self._settings.email_from_name,
                },
                "to": [{"email": message.to}],
                "subject": message.subject,
                "textContent": message.text,
                "htmlContent": message.html,
            },
        )
        response.raise_for_status()


def build_email_sender(settings: Settings, client: httpx.AsyncClient) -> EmailSender:
    if settings.email_driver == "console":
        return ConsoleEmailSender(Path(settings.storage_dir).parent / "dev-mail.log")
    if settings.email_driver == "file":
        return FileEmailSender(settings.email_file_path)
    return BrevoEmailSender(settings, client)


def render_email(
    to: str, subject: str, paragraphs: list[str], *, code: str | None = None
) -> EmailMessage:
    text_parts = [paragraphs[0], *([code] if code else []), *paragraphs[1:]]
    html = _templates.get_template("message.html.j2").render(
        subject=subject, paragraphs=paragraphs, code=code
    )
    return EmailMessage(
        to=to,
        subject=f"{subject} | Research Portal",
        text="\n\n".join(text_parts),
        html=html,
    )
