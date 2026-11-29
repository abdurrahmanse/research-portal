"""What a signed-in user may do with their own account."""

import uuid
from dataclasses import dataclass
from datetime import datetime

from app.core.errors import AppError
from app.core.security import hash_password, hash_token, verify_password
from app.infrastructure import rate_limit
from app.modules import audit
from app.modules.authentication import notifications, policies
from app.modules.authentication.models import TrustedDevice, User, UserSession
from app.modules.authentication.service import AuthService, Principal


@dataclass(frozen=True, slots=True)
class SignInRecord:
    id: uuid.UUID
    current: bool
    ip_address: str | None
    user_agent: str | None
    created_at: datetime
    expires_at: datetime


def _not_found() -> AppError:
    return AppError(404, "NOT_FOUND", "The record was not found.")


class AccountSettings(AuthService):
    async def _user(self, principal: Principal) -> User:
        user = await self.repo.user_by_id(principal.id, lock=True)
        assert user is not None  # noqa: S101  # the session proves it exists
        return user

    async def rename(self, principal: Principal, name: str) -> None:
        user = await self._user(principal)
        user.name = name
        audit.record(self.db, "user.renamed", info=self.info, actor_id=user.id)
        await self.db.commit()

    async def change_password(
        self, principal: Principal, current: str, new: str, session_token: str
    ) -> None:
        """Keeps this session and ends every other one."""
        user = await self._user(principal)
        key = self._failure_key(user.email)
        if int(await self.redis.get(key) or 0) >= policies.PASSWORD_FAILURE_LIMIT:
            raise rate_limit.too_many_requests(max(await self.redis.ttl(key), 1))
        if not await verify_password(user.password_hash, current):
            await rate_limit.hit(
                self.redis, key, int(policies.PASSWORD_FAILURE_WINDOW.total_seconds())
            )
            raise AppError(400, "WRONG_PASSWORD", "Your current password is incorrect.")
        if current == new:
            raise AppError(
                422, "SAME_PASSWORD", "Choose a password different from the current."
            )
        user.password_hash = await hash_password(new)
        await self.repo.end_other_access(user.id, hash_token(session_token))
        notifications.queue_alert(self.db, self._secret, user.email, "password-changed")
        audit.record(self.db, "auth.password_changed", info=self.info, actor_id=user.id)
        await self.db.commit()
        await self.redis.delete(key)

    async def sessions(
        self, principal: Principal, session_token: str
    ) -> list[SignInRecord]:
        current = hash_token(session_token)
        return [
            SignInRecord(
                s.id,
                s.token_hash == current,
                s.ip_address,
                s.user_agent,
                s.created_at,
                s.expires_at,
            )
            for s in await self.repo.sessions_of(principal.id)
        ]

    async def devices(self, principal: Principal) -> list[SignInRecord]:
        return [
            SignInRecord(d.id, False, None, d.user_agent, d.created_at, d.expires_at)
            for d in await self.repo.devices_of(principal.id)
        ]

    async def _revoke(
        self,
        principal: Principal,
        model: type[UserSession] | type[TrustedDevice],
        item_id: uuid.UUID,
        action: str,
    ) -> None:
        if not await self.repo.delete_owned(model, item_id, principal.id):
            raise _not_found()
        audit.record(self.db, action, info=self.info, actor_id=principal.id)
        await self.db.commit()

    async def revoke_session(self, principal: Principal, item_id: uuid.UUID) -> None:
        await self._revoke(principal, UserSession, item_id, "auth.session_revoked")

    async def forget_device(self, principal: Principal, item_id: uuid.UUID) -> None:
        await self._revoke(principal, TrustedDevice, item_id, "auth.device_forgotten")

    async def sign_out_everywhere(self, principal: Principal) -> None:
        await self.repo.end_all_access(principal.id)
        audit.record(
            self.db,
            "auth.signed_out_everywhere",
            info=self.info,
            actor_id=principal.id,
        )
        await self.db.commit()
