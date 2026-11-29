"""All queries on authentication tables. Used only inside this module."""

import uuid
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import delete, func, select, tuple_, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.models import (
    AccountStatus,
    Role,
    RoleAssignment,
    TeacherInvitation,
    TrustedDevice,
    User,
    UserSession,
)

_UNUSED = (
    TeacherInvitation.registered_at.is_(None),
    TeacherInvitation.revoked_at.is_(None),
)


class Repository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # Users and roles

    async def user_by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email))

    async def user_by_id(
        self, user_id: uuid.UUID, *, lock: bool = False
    ) -> User | None:
        query = select(User).where(User.id == user_id)
        if lock:
            query = query.with_for_update().execution_options(populate_existing=True)
        return await self.db.scalar(query)

    async def users_page(
        self,
        status: AccountStatus | None,
        after: tuple[datetime, uuid.UUID] | None,
        limit: int,
    ) -> Sequence[User]:
        query = select(User).order_by(User.created_at.desc(), User.id.desc())
        if status:
            query = query.where(User.status == status)
        if after:
            query = query.where(tuple_(User.created_at, User.id) < after)
        return (await self.db.scalars(query.limit(limit))).all()

    async def active_roles(
        self, user_ids: Sequence[uuid.UUID]
    ) -> dict[uuid.UUID, list[Role]]:
        rows = await self.db.execute(
            select(RoleAssignment.user_id, RoleAssignment.role)
            .where(
                RoleAssignment.user_id.in_(user_ids),
                RoleAssignment.revoked_at.is_(None),
            )
            .order_by(RoleAssignment.role)
        )
        result: dict[uuid.UUID, list[Role]] = {user_id: [] for user_id in user_ids}
        for user_id, role in rows:
            result[user_id].append(Role(role))
        return result

    async def lock_super_admins(self) -> int:
        """Counts active super admins, locking their rows against parallel change."""
        query = (
            select(User.id)
            .join(RoleAssignment, RoleAssignment.user_id == User.id)
            .where(
                User.status == AccountStatus.ACTIVE,
                RoleAssignment.role == Role.SUPER_ADMIN,
                RoleAssignment.revoked_at.is_(None),
            )
            .order_by(User.id)
            .with_for_update(of=User)
        )
        return len((await self.db.scalars(query)).all())

    # Invitations

    async def open_invitation(
        self, email: str, *, lock: bool = False
    ) -> TeacherInvitation | None:
        query = select(TeacherInvitation).where(
            TeacherInvitation.email == email,
            TeacherInvitation.expires_at > datetime.now(UTC),
            *_UNUSED,
        )
        if lock:
            query = query.with_for_update()
        return await self.db.scalar(query)

    async def unused_invitation(self, email: str) -> TeacherInvitation | None:
        return await self.db.scalar(
            select(TeacherInvitation).where(TeacherInvitation.email == email, *_UNUSED)
        )

    async def invitations_page(
        self, after: tuple[datetime, uuid.UUID] | None, limit: int
    ) -> Sequence[TeacherInvitation]:
        query = select(TeacherInvitation).order_by(
            TeacherInvitation.created_at.desc(), TeacherInvitation.id.desc()
        )
        if after:
            query = query.where(
                tuple_(TeacherInvitation.created_at, TeacherInvitation.id) < after
            )
        return (await self.db.scalars(query.limit(limit))).all()

    async def revoke_invitation(self, invitation_id: uuid.UUID) -> bool:
        revoked = await self.db.scalar(
            update(TeacherInvitation)
            .where(TeacherInvitation.id == invitation_id, *_UNUSED)
            .values(revoked_at=func.now())
            .returning(TeacherInvitation.id)
        )
        return revoked is not None

    # Sessions and trusted devices

    async def session_user(self, token_hash: str) -> User | None:
        return await self.db.scalar(
            select(User)
            .join(UserSession, UserSession.user_id == User.id)
            .where(
                UserSession.token_hash == token_hash,
                UserSession.expires_at > datetime.now(UTC),
                User.status == AccountStatus.ACTIVE,
            )
        )

    async def delete_session(self, token_hash: str) -> uuid.UUID | None:
        return await self.db.scalar(
            delete(UserSession)
            .where(UserSession.token_hash == token_hash)
            .returning(UserSession.user_id)
        )

    async def purge_expired(self, user_id: uuid.UUID) -> None:
        for model in (UserSession, TrustedDevice):
            await self.db.execute(
                delete(model).where(
                    model.user_id == user_id, model.expires_at <= datetime.now(UTC)
                )
            )

    async def is_trusted_device(self, user_id: uuid.UUID, token_hash: str) -> bool:
        found = await self.db.scalar(
            select(TrustedDevice.id).where(
                TrustedDevice.user_id == user_id,
                TrustedDevice.token_hash == token_hash,
                TrustedDevice.expires_at > datetime.now(UTC),
            )
        )
        return found is not None

    async def sessions_of(self, user_id: uuid.UUID) -> Sequence[UserSession]:
        query = (
            select(UserSession)
            .where(
                UserSession.user_id == user_id,
                UserSession.expires_at > datetime.now(UTC),
            )
            .order_by(UserSession.created_at.desc())
        )
        return (await self.db.scalars(query)).all()

    async def devices_of(self, user_id: uuid.UUID) -> Sequence[TrustedDevice]:
        query = (
            select(TrustedDevice)
            .where(
                TrustedDevice.user_id == user_id,
                TrustedDevice.expires_at > datetime.now(UTC),
            )
            .order_by(TrustedDevice.created_at.desc())
        )
        return (await self.db.scalars(query)).all()

    async def delete_owned(
        self,
        model: type[UserSession] | type[TrustedDevice],
        item_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> bool:
        """Deletes only when the record belongs to this user."""
        deleted = await self.db.scalar(
            delete(model)
            .where(model.id == item_id, model.user_id == user_id)
            .returning(model.id)
        )
        return deleted is not None

    async def end_other_access(self, user_id: uuid.UUID, keep_token_hash: str) -> None:
        await self.db.execute(
            delete(UserSession).where(
                UserSession.user_id == user_id,
                UserSession.token_hash != keep_token_hash,
            )
        )
        await self.db.execute(
            delete(TrustedDevice).where(TrustedDevice.user_id == user_id)
        )

    async def active_assignments(self, user_id: uuid.UUID) -> Sequence[RoleAssignment]:
        query = select(RoleAssignment).where(
            RoleAssignment.user_id == user_id, RoleAssignment.revoked_at.is_(None)
        )
        return (await self.db.scalars(query)).all()

    async def end_all_access(self, user_id: uuid.UUID) -> None:
        await self.db.execute(delete(UserSession).where(UserSession.user_id == user_id))
        await self.db.execute(
            delete(TrustedDevice).where(TrustedDevice.user_id == user_id)
        )
