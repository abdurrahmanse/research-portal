import uuid
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.models import AuditLog


@dataclass(frozen=True, slots=True)
class RequestInfo:
    ip_address: str | None = None
    user_agent: str | None = None


async def new_browser_for(
    db: AsyncSession, actor_id: uuid.UUID, user_agent: str | None
) -> bool:
    """True when the account has signed in before, but never with this browser."""
    agents = set(
        await db.scalars(
            select(AuditLog.user_agent)
            .where(AuditLog.actor_id == actor_id, AuditLog.action == "auth.signed_in")
            .distinct()
        )
    )
    return bool(agents) and (user_agent[:400] if user_agent else None) not in agents


def record(
    db: AsyncSession,
    action: str,
    *,
    info: RequestInfo | None = None,
    actor_id: uuid.UUID | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    """Adds the entry to the caller's transaction; the caller commits."""
    info = info or RequestInfo()
    db.add(
        AuditLog(
            action=action,
            actor_id=actor_id,
            target_type=target_type,
            target_id=target_id,
            ip_address=info.ip_address,
            user_agent=info.user_agent[:400] if info.user_agent else None,
            details=details,
        )
    )
