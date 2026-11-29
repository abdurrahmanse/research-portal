from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.modules.audit import schemas, service
from app.modules.authentication.dependencies import Database, require_permission
from app.modules.authentication.public import Permission, Principal
from app.shared.schemas import Page

router = APIRouter(prefix="/audit-logs", tags=["audit"])
Auditor = Annotated[Principal, Depends(require_permission(Permission.AUDIT_VIEW))]


@router.get("")
async def list_audit(
    _: Auditor,
    db: Database,
    action: str | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> Page[schemas.AuditOut]:
    return await service.history(db, action, cursor, limit)
