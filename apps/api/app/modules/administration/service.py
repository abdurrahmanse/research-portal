"""Access governance reads that are not account use cases."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure import outbox
from app.modules.administration.schemas import DeliveryResponse


async def email_deliveries(db: AsyncSession, limit: int) -> list[DeliveryResponse]:
    """Delivery status only. Message bodies are never part of the response."""
    return [
        DeliveryResponse.model_validate(item) for item in await outbox.recent(db, limit)
    ]
