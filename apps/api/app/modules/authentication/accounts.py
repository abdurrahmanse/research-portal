"""Account lifecycle: invitations, approval and suspension.

This is the public interface that administration and the command line use.
`actor` is None only for an operator on the server's command line.
"""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError
from app.modules import audit
from app.modules.authentication import notifications, policies
from app.modules.authentication.models import (
    AccountStatus,
    Role,
    RoleAssignment,
    TeacherInvitation,
    User,
)
from app.modules.authentication.repository import Repository
from app.modules.authentication.service import Principal
from app.shared.pagination import decode_cursor, encode_cursor


@dataclass(frozen=True, slots=True)
class Account:
    id: uuid.UUID
    name: str
    email: str
    status: AccountStatus
    proposed_role: Role
    roles: tuple[Role, ...]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class Invitation:
    id: uuid.UUID
    email: str
    proposed_role: Role
    state: str
    expires_at: datetime
    created_at: datetime


def _invitation(item: TeacherInvitation) -> Invitation:
    if item.registered_at:
        state = "REGISTERED"
    elif item.revoked_at:
        state = "REVOKED"
    else:
        state = "EXPIRED" if item.expires_at <= datetime.now(UTC) else "OPEN"
    return Invitation(
        item.id,
        item.email,
        Role(item.proposed_role),
        state,
        item.expires_at,
        item.created_at,
    )


def _conflict(message: str) -> AppError:
    return AppError(409, "CONFLICT", message)


def _not_found(what: str) -> AppError:
    return AppError(404, "NOT_FOUND", f"{what} was not found.")


class AccountService:
    def __init__(
        self,
        db: AsyncSession,
        settings: Settings,
        info: audit.RequestInfo | None = None,
    ) -> None:
        self.db = db
        self.repo = Repository(db)
        self.info = info or audit.RequestInfo()
        self._secret = settings.secret_key.get_secret_value()
        self._app_url = settings.allowed_origin

    def _audit(
        self,
        action: str,
        actor: Principal | None,
        target_type: str,
        target_id: uuid.UUID,
        **details: object,
    ) -> None:
        audit.record(
            self.db,
            action,
            info=self.info,
            actor_id=actor.id if actor else None,
            target_type=target_type,
            target_id=str(target_id),
            details={"via": "api" if actor else "cli", **details},
        )

    async def _account(self, user: User) -> Account:
        roles = (await self.repo.active_roles([user.id]))[user.id]
        return Account(
            user.id,
            user.name,
            user.email,
            AccountStatus(user.status),
            Role(user.proposed_role),
            tuple(roles),
            user.created_at,
        )

    async def find(self, email: str) -> Account | None:
        user = await self.repo.user_by_email(email)
        return await self._account(user) if user else None

    async def page(
        self, status: AccountStatus | None, cursor: str | None, limit: int
    ) -> tuple[list[Account], str | None]:
        after = decode_cursor(cursor) if cursor else None
        users = await self.repo.users_page(status, after, limit + 1)
        shown = users[:limit]
        roles = await self.repo.active_roles([user.id for user in shown])
        accounts = [
            Account(
                user.id,
                user.name,
                user.email,
                AccountStatus(user.status),
                Role(user.proposed_role),
                tuple(roles[user.id]),
                user.created_at,
            )
            for user in shown
        ]
        more = len(users) > limit
        next_cursor = (
            encode_cursor(shown[-1].created_at, shown[-1].id) if more else None
        )
        return accounts, next_cursor

    async def _locked(
        self,
        user_id: uuid.UUID,
        actor: Principal | None,
        *allowed: AccountStatus,
    ) -> User:
        if actor and actor.id == user_id:
            raise _conflict("You cannot change your own account.")
        user = await self.repo.user_by_id(user_id, lock=True)
        if user is None:
            raise _not_found("The account")
        if user.status not in allowed:
            raise _conflict("The account is no longer in a state that allows this.")
        return user

    async def approve(
        self, user_id: uuid.UUID, roles: Sequence[Role], actor: Principal | None
    ) -> Account:
        if not roles:
            raise AppError(422, "ROLE_REQUIRED", "Choose at least one role.")
        user = await self._locked(
            user_id, actor, AccountStatus.PENDING_APPROVAL, AccountStatus.REJECTED
        )
        user.status = AccountStatus.ACTIVE
        unique = sorted(set(roles))
        for role in unique:
            self.db.add(
                RoleAssignment(
                    user_id=user.id, role=role, granted_by=actor.id if actor else None
                )
            )
        self._audit("user.approved", actor, "user", user.id, roles=unique)
        notifications.queue_decision(
            self.db, self._secret, user.email, self._app_url, approved=True
        )
        await self.db.commit()
        return await self._account(user)

    async def reject(self, user_id: uuid.UUID, actor: Principal | None) -> Account:
        user = await self._locked(user_id, actor, AccountStatus.PENDING_APPROVAL)
        user.status = AccountStatus.REJECTED
        self._audit("user.rejected", actor, "user", user.id)
        notifications.queue_decision(
            self.db, self._secret, user.email, self._app_url, approved=False
        )
        await self.db.commit()
        return await self._account(user)

    async def suspend(self, user_id: uuid.UUID, actor: Principal | None) -> Account:
        # Lock the admins first, in a fixed order, so two admins cannot suspend
        # each other and leave nobody in charge.
        admins = await self.repo.lock_super_admins()
        user = await self._locked(user_id, actor, AccountStatus.ACTIVE)
        roles = (await self.repo.active_roles([user.id]))[user.id]
        if Role.SUPER_ADMIN in roles and admins <= 1:
            raise _conflict("The last active Super Admin cannot be suspended.")
        user.status = AccountStatus.SUSPENDED
        await self.repo.end_all_access(user.id)
        self._audit("user.suspended", actor, "user", user.id)
        notifications.queue_alert(self.db, self._secret, user.email, "suspended")
        await self.db.commit()
        return await self._account(user)

    async def reactivate(self, user_id: uuid.UUID, actor: Principal | None) -> Account:
        user = await self._locked(user_id, actor, AccountStatus.SUSPENDED)
        user.status = AccountStatus.ACTIVE
        self._audit("user.reactivated", actor, "user", user.id)
        notifications.queue_alert(self.db, self._secret, user.email, "reactivated")
        await self.db.commit()
        return await self._account(user)

    async def change_roles(
        self, user_id: uuid.UUID, roles: Sequence[Role], actor: Principal | None
    ) -> Account:
        """Ends removed assignments (history stays) and signs the user out."""
        if not roles:
            raise AppError(422, "ROLE_REQUIRED", "Choose at least one role.")
        admins = await self.repo.lock_super_admins()
        user = await self._locked(user_id, actor, AccountStatus.ACTIVE)
        current = {Role(a.role): a for a in await self.repo.active_assignments(user.id)}
        wanted = set(roles)
        if wanted == set(current):
            return await self._account(user)
        removed = set(current) - wanted
        if Role.SUPER_ADMIN in removed and admins <= 1:
            raise _conflict("The last active Super Admin cannot lose that role.")
        for role, assignment in current.items():
            if role not in wanted:
                assignment.revoked_at = datetime.now(UTC)
        for role in sorted(wanted - set(current)):
            self.db.add(
                RoleAssignment(
                    user_id=user.id, role=role, granted_by=actor.id if actor else None
                )
            )
        await self.repo.end_all_access(user.id)
        self._audit(
            "user.roles_changed",
            actor,
            "user",
            user.id,
            before=sorted(current),
            after=sorted(wanted),
        )
        notifications.queue_alert(self.db, self._secret, user.email, "roles-changed")
        await self.db.commit()
        return await self._account(user)

    async def invite(
        self, email: str, role: Role, actor: Principal | None
    ) -> Invitation:
        """Creates an invitation, or renews the unused one for this email."""
        if await self.repo.user_by_email(email):
            raise _conflict("An account already exists for this email.")
        item = await self.repo.unused_invitation(email)
        if item is None:
            item = TeacherInvitation(id=uuid.uuid4(), email=email)
            self.db.add(item)
        item.proposed_role = role
        item.expires_at = datetime.now(UTC) + policies.INVITATION_TTL
        self._audit(
            "invitation.created",
            actor,
            "invitation",
            item.id,
            email=email,
            proposed_role=role,
        )
        # Queued in the same transaction. The link carries no secret: only this
        # mailbox can complete registration, by receiving a code.
        notifications.queue_invitation(
            self.db, self._secret, email, self._app_url, item.expires_at
        )
        await self.db.commit()
        await self.db.refresh(item)
        return _invitation(item)

    async def revoke_invitation(
        self, invitation_id: uuid.UUID, actor: Principal | None
    ) -> None:
        if not await self.repo.revoke_invitation(invitation_id):
            raise _not_found("An unused invitation")
        self._audit("invitation.revoked", actor, "invitation", invitation_id)
        await self.db.commit()

    async def revoke_by_email(self, email: str) -> None:
        item = await self.repo.unused_invitation(email)
        if item is None:
            raise _not_found("An unused invitation")
        await self.revoke_invitation(item.id, None)

    async def invitation_page(
        self, cursor: str | None, limit: int
    ) -> tuple[list[Invitation], str | None]:
        after = decode_cursor(cursor) if cursor else None
        items = await self.repo.invitations_page(after, limit + 1)
        shown = items[:limit]
        more = len(items) > limit
        next_cursor = (
            encode_cursor(shown[-1].created_at, shown[-1].id) if more else None
        )
        return [_invitation(item) for item in shown], next_cursor
