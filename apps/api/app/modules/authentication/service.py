"""Authentication use cases. Each one commits its own transaction."""

import json
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from redis.asyncio import Redis
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    hash_password,
    hash_token,
    keyed_hash,
    new_token,
    verify_password,
)
from app.infrastructure import rate_limit
from app.modules import audit
from app.modules.authentication import notifications, policies
from app.modules.authentication.codes import CodeStore, Purpose
from app.modules.authentication.models import (
    AccountStatus,
    Role,
    TrustedDevice,
    User,
    UserSession,
)
from app.modules.authentication.repository import Repository


def invalid_code() -> AppError:
    # One answer for wrong, expired and never-issued codes: no account hints.
    return AppError(400, "INVALID_CODE", "The code is incorrect or has expired.")


def invalid_credentials() -> AppError:
    return AppError(401, "INVALID_CREDENTIALS", "The email or password is incorrect.")


def challenge_expired() -> AppError:
    return AppError(
        401, "CHALLENGE_EXPIRED", "Your sign-in attempt has expired. Sign in again."
    )


# Shown only after the correct password, so it reveals nothing to strangers.
_BLOCKED = {
    AccountStatus.PENDING_APPROVAL: (
        "ACCOUNT_PENDING",
        "Your account is waiting for administrator approval.",
    ),
    AccountStatus.REJECTED: (
        "ACCOUNT_REJECTED",
        "Your account request was not approved.",
    ),
    AccountStatus.SUSPENDED: (
        "ACCOUNT_SUSPENDED",
        "This account is suspended. Contact an administrator.",
    ),
}


def ensure_active(user: User) -> None:
    if user.status != AccountStatus.ACTIVE:
        raise AppError(403, *_BLOCKED[AccountStatus(user.status)])


@dataclass(frozen=True, slots=True)
class Principal:
    """The signed-in account, as other modules see it."""

    id: uuid.UUID
    name: str
    email: str
    roles: tuple[Role, ...]

    @property
    def permissions(self) -> frozenset[policies.Permission]:
        return policies.permissions_for(self.roles)


@dataclass(frozen=True, slots=True)
class SignedIn:
    session_token: str
    session_seconds: int
    trusted_device_token: str | None = None


@dataclass(frozen=True, slots=True)
class CodeRequired:
    challenge_token: str


class AuthService:
    def __init__(
        self,
        db: AsyncSession,
        redis: Redis,
        settings: Settings,
        info: audit.RequestInfo,
    ) -> None:
        self.db = db
        self.repo = Repository(db)
        self.redis = redis
        self.info = info
        self._prefix = settings.redis_prefix
        self._secret = settings.secret_key.get_secret_value()
        self._codes = CodeStore(redis, self._prefix, self._secret)

    async def _queue_code(self, purpose: Purpose, subject: str, email: str) -> None:
        code = await self._codes.issue(purpose, subject, email)
        if code is not None:
            notifications.queue_code(self.db, self._secret, email, purpose, code)
            await self.db.commit()

    # Registration

    async def request_registration_code(self, email: str) -> None:
        if await self.repo.user_by_email(email):
            return
        if await self.repo.open_invitation(email) is None:
            return
        await self._queue_code(Purpose.REGISTRATION, email, email)

    async def register(self, email: str, code: str, name: str, password: str) -> None:
        """Creates an account that waits for approval and has no role yet."""
        if not await self._codes.consume(Purpose.REGISTRATION, email, code):
            raise invalid_code()
        password_hash = await hash_password(password)
        # The row lock stops two requests from using one invitation.
        invitation = await self.repo.open_invitation(email, lock=True)
        if invitation is None:
            raise invalid_code()
        user = User(
            id=uuid.uuid4(),
            name=name,
            email=email,
            password_hash=password_hash,
            status=AccountStatus.PENDING_APPROVAL,
            proposed_role=invitation.proposed_role,
        )
        self.db.add(user)
        invitation.registered_at = datetime.now(UTC)
        audit.record(
            self.db,
            "user.registered",
            info=self.info,
            actor_id=user.id,
            target_type="user",
            target_id=str(user.id),
        )
        try:
            await self.db.commit()
        except IntegrityError as error:
            await self.db.rollback()
            raise invalid_code() from error

    # Sign-in

    def _failure_key(self, email: str) -> str:
        return f"{self._prefix}:password-failures:{keyed_hash(self._secret, email)}"

    async def _fail_sign_in(self, step: str, user: User | None) -> None:
        audit.record(
            self.db,
            "auth.sign_in_failed",
            info=self.info,
            actor_id=user.id if user else None,
            details={"step": step},
        )
        await self.db.commit()

    async def _roles(self, user_id: uuid.UUID) -> list[Role]:
        return (await self.repo.active_roles([user_id]))[user_id]

    async def login(
        self,
        email: str,
        password: str,
        trusted_token: str | None,
        previous_session: str | None,
    ) -> SignedIn | CodeRequired:
        key = self._failure_key(email)
        if int(await self.redis.get(key) or 0) >= policies.PASSWORD_FAILURE_LIMIT:
            raise rate_limit.too_many_requests(max(await self.redis.ttl(key), 1))

        user = await self.repo.user_by_email(email)
        stored = user.password_hash if user else DUMMY_PASSWORD_HASH
        if not await verify_password(stored, password) or user is None:
            await rate_limit.hit(
                self.redis, key, int(policies.PASSWORD_FAILURE_WINDOW.total_seconds())
            )
            await self._fail_sign_in("password", user)
            raise invalid_credentials()
        if user.status != AccountStatus.ACTIVE:
            await self._fail_sign_in(user.status.lower(), user)
            ensure_active(user)
        await self.redis.delete(key)

        privileged = policies.is_privileged(await self._roles(user.id))
        if (
            not privileged
            and trusted_token
            and await self.repo.is_trusted_device(user.id, hash_token(trusted_token))
        ):
            return await self._start_session(user, previous_session)

        token = new_token()
        await self.redis.set(
            self._challenge_key(token),
            json.dumps({"user_id": str(user.id), "credential": self._stamp(user)}),
            ex=policies.LOGIN_CHALLENGE_TTL,
        )
        await self._queue_code(Purpose.LOGIN, hash_token(token), user.email)
        return CodeRequired(token)

    def _challenge_key(self, token: str) -> str:
        return f"{self._prefix}:login-challenge:{hash_token(token)}"

    def _stamp(self, user: User) -> str:
        """Changes with the password, which voids challenges made before it."""
        return keyed_hash(self._secret, "credential", user.password_hash)

    async def _challenge_user(self, token: str) -> User:
        raw = await self.redis.get(self._challenge_key(token))
        if raw is None:
            raise challenge_expired()
        data = json.loads(raw)
        user = await self.repo.user_by_id(uuid.UUID(data["user_id"]))
        if user is None or self._stamp(user) != data["credential"]:
            raise challenge_expired()
        ensure_active(user)
        return user

    async def resend_login_code(self, challenge: str | None) -> None:
        if not challenge:
            raise challenge_expired()
        user = await self._challenge_user(challenge)
        await self._queue_code(Purpose.LOGIN, hash_token(challenge), user.email)

    async def verify_login(
        self,
        challenge: str | None,
        code: str,
        trust_device: bool,
        previous_session: str | None,
    ) -> SignedIn:
        if not challenge:
            raise challenge_expired()
        user = await self._challenge_user(challenge)
        if not await self._codes.consume(Purpose.LOGIN, hash_token(challenge), code):
            await self._fail_sign_in("code", user)
            raise invalid_code()
        # Deleting first makes the challenge single-use.
        if not await self.redis.delete(self._challenge_key(challenge)):
            raise challenge_expired()
        return await self._start_session(
            user, previous_session, trust_device=trust_device
        )

    async def _start_session(
        self,
        user: User,
        previous_session: str | None,
        *,
        trust_device: bool = False,
    ) -> SignedIn:
        privileged = policies.is_privileged(await self._roles(user.id))
        ttl = policies.PRIVILEGED_SESSION_TTL if privileged else policies.SESSION_TTL
        now = datetime.now(UTC)
        # Rotation: the browser's old session ends when it receives a new one.
        if previous_session:
            await self.repo.delete_session(hash_token(previous_session))
        await self.repo.purge_expired(user.id)
        session_token = new_token()
        self.db.add(
            UserSession(
                user_id=user.id,
                token_hash=hash_token(session_token),
                expires_at=now + ttl,
                ip_address=self.info.ip_address,
                user_agent=(self.info.user_agent or "")[:400] or None,
            )
        )
        device_token = None
        if trust_device and not privileged:
            device_token = new_token()
            self.db.add(
                TrustedDevice(
                    user_id=user.id,
                    token_hash=hash_token(device_token),
                    expires_at=now + policies.TRUSTED_DEVICE_TTL,
                    user_agent=(self.info.user_agent or "")[:400] or None,
                )
            )
        if await audit.new_browser_for(self.db, user.id, self.info.user_agent):
            notifications.queue_alert(
                self.db,
                self._secret,
                user.email,
                "new-sign-in",
                detail=f"Browser: {(self.info.user_agent or 'unknown')[:120]}",
            )
        audit.record(self.db, "auth.signed_in", info=self.info, actor_id=user.id)
        await self.db.commit()
        return SignedIn(session_token, int(ttl.total_seconds()), device_token)

    # Sessions

    async def principal(self, session_token: str | None) -> Principal | None:
        if not session_token:
            return None
        user = await self.repo.session_user(hash_token(session_token))
        if user is None:
            return None
        roles = await self._roles(user.id)
        return Principal(user.id, user.name, user.email, tuple(roles))

    async def logout(self, session_token: str | None) -> None:
        if not session_token:
            return
        user_id = await self.repo.delete_session(hash_token(session_token))
        if user_id:
            audit.record(self.db, "auth.signed_out", info=self.info, actor_id=user_id)
        await self.db.commit()

    # Password reset

    async def request_password_reset(self, email: str) -> None:
        user = await self.repo.user_by_email(email)
        if user is not None and user.status == AccountStatus.ACTIVE:
            await self._queue_code(Purpose.PASSWORD_RESET, email, email)

    async def reset_password(self, email: str, code: str, password: str) -> None:
        if not await self._codes.consume(Purpose.PASSWORD_RESET, email, code):
            raise invalid_code()
        user = await self.repo.user_by_email(email)
        if user is None or user.status != AccountStatus.ACTIVE:
            raise invalid_code()
        user.password_hash = await hash_password(password)
        await self.repo.end_all_access(user.id)
        audit.record(self.db, "auth.password_reset", info=self.info, actor_id=user.id)
        notifications.queue_alert(self.db, self._secret, user.email, "password-changed")
        await self.db.commit()
        await self.redis.delete(self._failure_key(email))
