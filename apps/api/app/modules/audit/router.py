import uuid
from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, tuple_

from app.modules.audit.models import AuditLog
from app.modules.authentication.dependencies import Database, require_permission
from app.modules.authentication.public import Permission, Principal
from app.shared.pagination import decode_cursor, encode_cursor
from app.shared.schemas import Output, Page

router = APIRouter(prefix="/audit-logs", tags=["audit"])
Auditor = Annotated[Principal, Depends(require_permission(Permission.AUDIT_VIEW))]


class AuditOut(Output):
    id: uuid.UUID
    action: str
    actor_id: uuid.UUID | None
    target_type: str | None
    ip_address: str | None
    details: dict[str, Any] | None
    occurred_at: datetime


@router.get("")
async def list_audit(
    _: Auditor,
    db: Database,
    action: str | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> Page[AuditOut]:
    query = select(AuditLog)
    if action:
        query = query.where(AuditLog.action.startswith(action, autoescape=True))
    if cursor:
        query = query.where(
            tuple_(AuditLog.occurred_at, AuditLog.id) < decode_cursor(cursor)
        )
    rows = list(
        (
            await db.scalars(
                query.order_by(AuditLog.occurred_at.desc(), AuditLog.id.desc()).limit(
                    limit + 1
                )
            )
        ).all()
    )
    more = len(rows) > limit
    rows = rows[:limit]
    return Page(
        items=[AuditOut.model_validate(r) for r in rows],
        next_cursor=encode_cursor(rows[-1].occurred_at, rows[-1].id) if more else None,
    )
