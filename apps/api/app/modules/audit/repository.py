import uuid
from collections.abc import Sequence

from sqlalchemy import select, tuple_

from app.modules.audit.models import AuditLog
from app.shared.pagination import decode_cursor
from app.shared.repository import BaseRepository


class AuditRepository(BaseRepository):
    async def newest(
        self, action_prefix: str | None, cursor: str | None, limit: int
    ) -> Sequence[AuditLog]:
        """Newest first, keyset on (occurred_at, id)."""
        query = select(AuditLog)
        if action_prefix:
            query = query.where(
                AuditLog.action.startswith(action_prefix, autoescape=True)
            )
        if cursor:
            query = query.where(
                tuple_(AuditLog.occurred_at, AuditLog.id) < decode_cursor(cursor)
            )
        query = query.order_by(AuditLog.occurred_at.desc(), AuditLog.id.desc())
        return (await self.db.scalars(query.limit(limit))).all()

    async def sign_in_agents(self, actor_id: uuid.UUID) -> set[str | None]:
        query = (
            select(AuditLog.user_agent)
            .where(AuditLog.actor_id == actor_id, AuditLog.action == "auth.signed_in")
            .distinct()
        )
        return set(await self.db.scalars(query))
