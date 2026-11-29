import uuid
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import Field
from sqlalchemy import select

from app.modules import audit
from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    limit,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal, RouteLimit
from app.modules.certificates import pdf, service
from app.modules.certificates.models import IssuedDocument
from app.modules.research import public as research
from app.shared.db import conflict, get_or_404
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Input, Output, Page

router = APIRouter(prefix="/certificates", tags=["certificates"])
public_router = APIRouter(prefix="/public", tags=["public verification"])
Issuer = Annotated[
    Principal, Depends(require_permission(Permission.CERTIFICATES_ISSUE))
]


class IssuedOut(ProjectRecordOut):
    student_id: uuid.UUID
    student_name: str
    kind: str
    serial_no: str
    verify_code: str
    status: str
    issued_by: str
    issued_on: date
    revoked_reason: str | None


class IssueIn(Input):
    project_id: uuid.UUID
    student_id: uuid.UUID
    kind: Literal[
        "COMPLETION_CERTIFICATE",
        "ENROLLMENT_LETTER",
        "SUPERVISOR_APPLICATION",
        "EXTENSION_APPLICATION",
    ]


class RevokeIn(Input):
    reason: str = Field(min_length=5, max_length=500)


class VerificationOut(Output):
    """Only what the blueprint allows a stranger to see."""

    valid: bool
    kind: str
    serial_no: str
    student: str
    program: str
    title: str
    issued_on: date


@router.get("")
async def list_issued(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[IssuedOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, IssuedDocument, **filters.kwargs
    )
    return Page(
        items=research.present(
            IssuedOut,
            rows,
            projects,
            lambda r: {"student_name": r.snapshot["student"]},
        ),
        next_cursor=next_cursor,
    )


@router.post("", status_code=201)
async def issue(body: IssueIn, user: CurrentUser, db: Database) -> Created:
    item = await service.issue(db, user, body.project_id, body.student_id, body.kind)
    return Created(id=item.id)


@router.post("/{item_id}/revocation", status_code=204)
async def revoke(
    item_id: uuid.UUID, body: RevokeIn, actor: Issuer, db: Database
) -> None:
    item = await get_or_404(db, IssuedDocument, item_id)
    await research.require_view(db, actor, item.project_id)
    if item.status == "REVOKED":
        raise conflict("It is already revoked.")
    item.status, item.revoked_reason = "REVOKED", body.reason
    audit.record(
        db,
        "certificate.revoked",
        actor_id=actor.id,
        target_type="issued_document",
        target_id=str(item.id),
    )
    await db.commit()


@router.get("/{item_id}/pdf")
async def download(
    item_id: uuid.UUID, request: Request, user: CurrentUser, db: Database
) -> Response:
    item = await get_or_404(db, IssuedDocument, item_id)
    await research.require_view(db, user, item.project_id)
    url = f"{request.app.state.settings.allowed_origin}/verify/{item.verify_code}"
    content = pdf.render(
        item.kind,
        item.serial_no,
        item.issued_on.isoformat(),
        item.snapshot,
        url,
        item.status == "REVOKED",
    )
    audit.record(
        db,
        "certificate.downloaded",
        actor_id=user.id,
        target_type="issued_document",
        target_id=str(item.id),
    )
    await db.commit()
    return Response(
        content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{item.serial_no}.pdf"'},
    )


@public_router.get("/verify/{code}", dependencies=[Depends(limit(RouteLimit(30, 60)))])
async def verify(code: str, db: Database) -> VerificationOut:
    item = await db.scalar(
        select(IssuedDocument).where(IssuedDocument.verify_code == code)
    )
    if item is None:
        await get_or_404(db, IssuedDocument, uuid.UUID(int=0))
    assert item is not None  # noqa: S101
    return VerificationOut(
        valid=item.status == "ISSUED",
        kind=item.kind,
        serial_no=item.serial_no,
        student=item.snapshot["student"],
        program=item.snapshot["program"],
        title=item.snapshot["title"],
        issued_on=item.issued_on,
    )
