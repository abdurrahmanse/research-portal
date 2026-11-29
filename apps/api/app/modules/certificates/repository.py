import uuid

from sqlalchemy import select

from app.modules.certificates.models import SERIAL_NUMBER, IssuedDocument
from app.shared.db import get_or_404, next_number
from app.shared.repository import BaseRepository


class CertificateRepository(BaseRepository):
    async def get(self, item_id: uuid.UUID) -> IssuedDocument:
        return await get_or_404(self.db, IssuedDocument, item_id)

    async def by_code(self, code: str) -> IssuedDocument | None:
        query = select(IssuedDocument).where(IssuedDocument.verify_code == code)
        return await self.db.scalar(query)

    async def next_serial(self) -> int:
        return await next_number(self.db, SERIAL_NUMBER)
