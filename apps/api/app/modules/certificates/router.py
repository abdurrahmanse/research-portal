import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response

from app.modules.authentication.dependencies import (
    CurrentUser,
    Database,
    limit,
    require_permission,
)
from app.modules.authentication.public import Permission, Principal, RouteLimit
from app.modules.certificates import schemas, service
from app.modules.research import public as research
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/certificates", tags=["certificates"])
public_router = APIRouter(prefix="/public", tags=["public verification"])
Issuer = Annotated[
    Principal, Depends(require_permission(Permission.CERTIFICATES_ISSUE))
]


@router.get("")
async def list_issued(
    user: CurrentUser, db: Database, filters: Annotated[research.Filters, Depends()]
) -> Page[schemas.IssuedOut]:
    return await service.list_issued(db, user, filters)


@router.post("", status_code=201)
async def issue(body: schemas.IssueIn, user: CurrentUser, db: Database) -> Created:
    return await service.issue(db, user, body)


@router.post("/{item_id}/revocation", status_code=204)
async def revoke(
    item_id: uuid.UUID, body: schemas.RevokeIn, actor: Issuer, db: Database
) -> None:
    await service.revoke(db, actor, item_id, body.reason)


@router.get("/{item_id}/pdf")
async def download(
    item_id: uuid.UUID, request: Request, user: CurrentUser, db: Database
) -> Response:
    app_url = request.app.state.settings.allowed_origin
    document = await service.render_pdf(db, user, item_id, app_url)
    return Response(
        document.content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{document.file_name}"'},
    )


@public_router.get("/verify/{code}", dependencies=[Depends(limit(RouteLimit(30, 60)))])
async def verify(code: str, db: Database) -> schemas.VerificationOut:
    return await service.verify(db, code)
