import uuid
from datetime import datetime
from typing import Any

from app.shared.schemas import Output


class AuditOut(Output):
    id: uuid.UUID
    action: str
    actor_id: uuid.UUID | None
    target_type: str | None
    ip_address: str | None
    details: dict[str, Any] | None
    occurred_at: datetime
