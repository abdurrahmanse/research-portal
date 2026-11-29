import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import FileResponse

from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.documents import schemas, service
from app.modules.documents.storage import MAX_BYTES
from app.modules.research import public as research
from app.shared.schemas import Created, Page

router = APIRouter(prefix="/documents", tags=["documents"])


def _root(request: Request) -> Path:
    return Path(request.app.state.settings.storage_dir)


@router.get("")
async def list_documents(
    user: CurrentUser,
    db: Database,
    filters: Annotated[research.Filters, Depends()],
) -> Page[schemas.DocumentOut]:
    return await service.list_documents(db, user, filters)


@router.post("", status_code=201)
async def upload(
    request: Request,
    user: CurrentUser,
    db: Database,
    project_id: Annotated[uuid.UUID, Form()],
    kind: Annotated[schemas.Kind, Form()],
    title: Annotated[str, Form(min_length=3, max_length=200)],
    file: Annotated[UploadFile, File()],
) -> Created:
    item = service.Upload(
        project_id,
        kind,
        title,
        file.filename or "",
        # One byte more than allowed, so the size check can refuse it.
        await file.read(MAX_BYTES + 1),
    )
    return await service.upload(db, user, _root(request), item)


@router.get("/versions/{version_id}/file")
async def download(
    version_id: uuid.UUID, request: Request, user: CurrentUser, db: Database
) -> FileResponse:
    stored = await service.open_version(db, user, _root(request), version_id)
    # Always a download: uploaded content is never rendered by the application.
    return FileResponse(
        stored.path, media_type=stored.content_type, filename=stored.file_name
    )
