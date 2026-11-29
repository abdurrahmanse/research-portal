import secrets
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules import audit
from app.modules.authentication.public import Principal
from app.modules.certificates import pdf, snapshot
from app.modules.certificates.eligibility import require_eligible
from app.modules.certificates.models import IssuedDocument
from app.modules.certificates.repository import CertificateRepository
from app.modules.certificates.schemas import IssuedOut, IssueIn, VerificationOut
from app.modules.research import public as research
from app.shared.db import conflict, not_found
from app.shared.schemas import Created, Page

PREFIX = {
    "COMPLETION_CERTIFICATE": "CERT",
    "ENROLLMENT_LETTER": "LET",
    "SUPERVISOR_APPLICATION": "APP",
    "EXTENSION_APPLICATION": "APP",
}


@dataclass(frozen=True, slots=True)
class Rendered:
    file_name: str
    content: bytes


def _audit(db: AsyncSession, user: Principal, action: str, item_id: uuid.UUID) -> None:
    audit.record(
        db,
        action,
        actor_id=user.id,
        target_type="issued_document",
        target_id=str(item_id),
    )


async def list_issued(
    db: AsyncSession, user: Principal, filters: research.Filters
) -> Page[IssuedOut]:
    async def student_names(_: list[Any]) -> Callable[[Any], dict[str, Any]]:
        return lambda r: {"student_name": r.snapshot["student"]}

    return await research.record_page(
        db, user, IssuedDocument, IssuedOut, filters, enrich=student_names
    )


async def issue(db: AsyncSession, user: Principal, body: IssueIn) -> Created:
    project = await research.require_view(db, user, body.project_id)
    await require_eligible(db, user, project, body.kind)
    facts = await snapshot.take(db, project, body.student_id)
    number = await CertificateRepository(db).next_serial()
    item = IssuedDocument(
        id=uuid.uuid4(),
        **body.model_dump(),
        serial_no=f"{PREFIX[body.kind]}-{date.today().year}-{number:05d}",
        verify_code=secrets.token_urlsafe(24),
        snapshot=facts,
        issued_by=user.name,
        issued_on=date.today(),
    )
    db.add(item)
    research.record_change(
        db,
        user,
        body.project_id,
        "certificate.issued",
        f"{item.serial_no} issued for {facts['student']}",
        target_type="issued_document",
        target_id=item.id,
        details={"serial_no": item.serial_no},
    )
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise conflict(
            "A valid certificate already exists. Revoke it before reissuing."
        ) from error
    return Created(id=item.id)


async def revoke(
    db: AsyncSession, actor: Principal, item_id: uuid.UUID, reason: str
) -> None:
    item = await CertificateRepository(db).get(item_id)
    await research.require_view(db, actor, item.project_id)
    if item.status == "REVOKED":
        raise conflict("It is already revoked.")
    item.status, item.revoked_reason = "REVOKED", reason
    _audit(db, actor, "certificate.revoked", item.id)
    await db.commit()


async def render_pdf(
    db: AsyncSession, user: Principal, item_id: uuid.UUID, app_url: str
) -> Rendered:
    item = await CertificateRepository(db).get(item_id)
    await research.require_view(db, user, item.project_id)
    content = pdf.render(
        item.kind,
        item.serial_no,
        item.issued_on.isoformat(),
        item.snapshot,
        f"{app_url}/verify/{item.verify_code}",
        item.status == "REVOKED",
    )
    _audit(db, user, "certificate.downloaded", item.id)
    await db.commit()
    return Rendered(f"{item.serial_no}.pdf", content)


async def verify(db: AsyncSession, code: str) -> VerificationOut:
    item = await CertificateRepository(db).by_code(code)
    if item is None:
        raise not_found()
    return VerificationOut(
        valid=item.status == "ISSUED",
        kind=item.kind,
        serial_no=item.serial_no,
        student=item.snapshot["student"],
        program=item.snapshot["program"],
        title=item.snapshot["title"],
        issued_on=item.issued_on,
    )
