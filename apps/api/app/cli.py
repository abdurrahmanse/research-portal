"""Server-side account management, including the first Super Admin."""

import argparse
import asyncio
import sys

import httpx
from pydantic import TypeAdapter, ValidationError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import Settings, get_settings
from app.core.errors import AppError
from app.infrastructure.email import build_email_sender, render_email
from app.modules.authentication.public import AccountService, Email, Role

ROLES = [role.value for role in Role]


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="teacher", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    invite = commands.add_parser("invite", help="allow an email to register")
    invite.add_argument("email")
    invite.add_argument("role", nargs="?", default=Role.FACULTY.value, choices=ROLES)
    approve = commands.add_parser("approve", help="activate a pending account")
    approve.add_argument("email")
    approve.add_argument("roles", nargs="*", choices=[[], *ROLES])
    commands.add_parser("list", help="show accounts and invitations")
    commands.add_parser(
        "test-email", help="send one message now with the configured driver"
    ).add_argument("email")
    for name, text in [
        ("reject", "refuse a pending account"),
        ("revoke", "withdraw an unused invitation"),
        ("suspend", "block an account and end its sessions"),
        ("reactivate", "restore a suspended account"),
    ]:
        commands.add_parser(name, help=text).add_argument("email")
    return parser


async def _execute(
    args: argparse.Namespace, service: AccountService, app_url: str
) -> str:
    if args.command == "list":
        accounts, _ = await service.page(None, None, 100)
        invitations, _ = await service.invitation_page(None, 100)
        lines = ["Accounts (newest 100):"]
        lines += [
            f"  {a.email:40} {a.status.value:17} {', '.join(a.roles) or '-'}"
            for a in accounts
        ]
        lines.append("Invitations (newest 100):")
        lines += [
            f"  {i.email:40} {i.state:17} {i.proposed_role.value}" for i in invitations
        ]
        return "\n".join(lines)

    email = TypeAdapter(Email).validate_python(args.email)
    if args.command == "invite":
        item = await service.invite(email, Role(args.role), None)
        return (
            f"Invited {email}. They can register at {app_url}/auth/register "
            f"before {item.expires_at:%Y-%m-%d}."
        )
    if args.command == "revoke":
        await service.revoke_by_email(email)
        return "Invitation revoked."

    account = await service.find(email)
    if account is None:
        raise AppError(404, "NOT_FOUND", "No account found for that email.")
    if args.command == "approve":
        roles = [Role(role) for role in args.roles] or [account.proposed_role]
        result = await service.approve(account.id, roles, None)
        return f"Approved with roles: {', '.join(result.roles)}."
    action = {
        "reject": service.reject,
        "suspend": service.suspend,
        "reactivate": service.reactivate,
    }[args.command]
    return f"Account is now {(await action(account.id, None)).status.value}."


async def _send_test(settings: Settings, to: str) -> str:
    message = render_email(
        to,
        "Test message",
        ["This confirms that Research Portal can send email."],
    )
    async with httpx.AsyncClient(timeout=15) as client:
        try:
            await build_email_sender(settings, client).send(message)
        except httpx.HTTPStatusError as error:
            # The provider's explanation helps; it holds no secret of ours.
            raise AppError(
                502,
                "EMAIL_REJECTED",
                f"Brevo rejected it ({error.response.status_code}): "
                f"{error.response.text[:300]}",
            ) from error
        except httpx.HTTPError as error:
            raise AppError(
                502, "EMAIL_FAILED", f"Could not reach Brevo: {type(error).__name__}"
            ) from error
    if settings.email_driver != "brevo":
        return (
            f"Printed only: EMAIL_DRIVER is '{settings.email_driver}', so nothing "
            "was sent. Set it to 'brevo' in .env to test real delivery."
        )
    return f"Brevo accepted the message for {to}. Check the inbox and spam folder."


async def _run(args: argparse.Namespace) -> str:
    settings = get_settings()
    if args.command == "test-email":
        recipient = TypeAdapter(Email).validate_python(args.email)
        return await _send_test(settings, recipient)
    engine = create_async_engine(settings.database_url)
    try:
        async with async_sessionmaker(engine, expire_on_commit=False)() as db:
            service = AccountService(db, settings)
            return await _execute(args, service, settings.allowed_origin)
    finally:
        await engine.dispose()


def main() -> None:
    args = _parser().parse_args()
    try:
        print(asyncio.run(_run(args)))
    except ValidationError:
        sys.exit("Enter a valid email address.")
    except AppError as error:
        sys.exit(error.message)


if __name__ == "__main__":
    main()
