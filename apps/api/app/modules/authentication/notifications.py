"""Account emails. M19 will take over general notifications. No email contains
confidential records."""

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure import outbox
from app.infrastructure.email import render_email
from app.modules.authentication import policies
from app.modules.authentication.codes import Purpose

_IGNORE = "If you did not request this, you can ignore this email."
_CODES = {
    Purpose.REGISTRATION: ("Confirm your email", "Use this code to register."),
    Purpose.LOGIN: ("Your sign-in code", "Use this code to finish signing in."),
    Purpose.PASSWORD_RESET: (
        "Reset your password",
        "Use this code to set a new password.",
    ),
}


def queue_code(
    db: AsyncSession, secret: str, email: str, purpose: Purpose, code: str
) -> None:
    subject, intro = _CODES[purpose]
    minutes = int(policies.CODE_TTL.total_seconds() // 60)
    expiry = f"The code expires in {minutes} minutes. Never share it with anyone."
    message = render_email(email, subject, [intro, expiry, _IGNORE], code=code)
    # An expired code is useless, so stop trying to deliver it.
    outbox.enqueue(db, secret, message, ttl=policies.CODE_TTL)


def queue_invitation(
    db: AsyncSession,
    secret: str,
    email: str,
    app_url: str,
    expires_at: datetime,
) -> None:
    lines = [
        "A teacher account has been approved for this email address. Register here:",
        f"{app_url}/auth/register",
        f"The invitation expires on {expires_at:%d %B %Y}. An administrator "
        "reviews each registration before the account can be used.",
        "If you were not expecting this, you can ignore this email.",
    ]
    message = render_email(email, "You are invited to Research Portal", lines)
    outbox.enqueue(db, secret, message, ttl=expires_at - datetime.now(UTC))


def queue_decision(
    db: AsyncSession, secret: str, email: str, app_url: str, *, approved: bool
) -> None:
    if approved:
        subject = "Your account is approved"
        lines = [f"You can now sign in at {app_url}/auth/login."]
    else:
        subject = "Your account request"
        lines = [
            "Your account request was not approved. "
            "Contact the research office if you think this is a mistake."
        ]
    outbox.enqueue(db, secret, render_email(email, subject, lines))


_ALERTS = {
    "new-sign-in": (
        "New sign-in to your account",
        "Your account was just used to sign in from a browser not seen before.",
    ),
    "password-changed": (
        "Your password was changed",
        "The password of your account was changed.",
    ),
    "suspended": ("Your account is suspended", "An administrator suspended it."),
    "reactivated": ("Your account is active again", "You can sign in again."),
    "roles-changed": (
        "Your roles changed",
        "An administrator changed the roles of your account. Sign in again.",
    ),
}


def queue_alert(
    db: AsyncSession, secret: str, email: str, kind: str, *, detail: str = ""
) -> None:
    """Security alerts carry no codes, passwords or research content."""
    subject, intro = _ALERTS[kind]
    lines = [intro, *([detail] if detail else [])]
    lines.append(
        "If you did not expect this, reset your password now and tell an administrator."
    )
    outbox.enqueue(db, secret, render_email(email, subject, lines))
