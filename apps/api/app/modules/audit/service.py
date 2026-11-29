import uuid
from dataclasses import dataclass
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.models import AuditLog
from app.modules.audit.repository import AuditRepository
from app.modules.audit.schemas import AuditOut
from app.shared.pagination import encode_cursor
from app.shared.schemas import Page


@dataclass(frozen=True, slots=True)
class RequestInfo:
    ip_address: str | None = None
    user_agent: str | None = None


async def new_browser_for(
    db: AsyncSession, actor_id: uuid.UUID, user_agent: str | None
) -> bool:
    """True when the account has signed in before, but never with this browser."""
    agents = await AuditRepository(db).sign_in_agents(actor_id)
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


async def history(
    db: AsyncSession, action_prefix: str | None, cursor: str | None, limit: int
) -> Page[AuditOut]:
    # One extra row tells whether another page exists.
    rows = list(await AuditRepository(db).newest(action_prefix, cursor, limit + 1))
    more = len(rows) > limit
    rows = rows[:limit]
    return Page(
        items=[AuditOut.model_validate(r) for r in rows],
        next_cursor=encode_cursor(rows[-1].occurred_at, rows[-1].id) if more else None,
    )
