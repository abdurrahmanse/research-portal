import uuid
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select

from app.modules import audit
from app.modules.authentication.dependencies import CurrentUser, Database
from app.modules.documents import public as documents
from app.modules.documents.models import Document, DocumentVersion
from app.modules.documents.storage import MAX_BYTES, LocalStorage
from app.modules.research import public as research
from app.modules.workflow import public as workflow
from app.shared.db import conflict, get_or_404
from app.shared.records import ProjectRecordOut
from app.shared.schemas import Created, Output, Page

router = APIRouter(prefix="/documents", tags=["documents"])
Kind = Literal[
    "PROPOSAL",
    "PRESENTATION",
    "PROGRESS_REPORT",
    "THESIS",
    "SIMILARITY_REPORT",
    "PAPER",
    "MINUTES",
    "OTHER",
]


class VersionOut(Output):
    id: uuid.UUID
    version_no: int
    file_name: str
    size_bytes: int
    uploaded_by: str
    created_at: datetime


class DocumentOut(ProjectRecordOut):
    kind: str
    title: str
    versions: list[VersionOut]


def _root(request: Request) -> Path:
    return Path(request.app.state.settings.storage_dir)


@router.get("")
async def list_documents(
    user: CurrentUser,
    db: Database,
    filters: Annotated[research.Filters, Depends()],
) -> Page[DocumentOut]:
    rows, next_cursor, projects = await research.scoped_page(
        db, user, Document, **filters.kwargs
    )
    versions: defaultdict[uuid.UUID, list[VersionOut]] = defaultdict(list)
    for version in await db.scalars(
        select(DocumentVersion)
        .where(DocumentVersion.document_id.in_([r.id for r in rows]))
        .order_by(DocumentVersion.version_no.desc())
    ):
        versions[version.document_id].append(VersionOut.model_validate(version))
    return Page(
        items=research.present(
            DocumentOut, rows, projects, lambda r: {"versions": versions[r.id]}
        ),
        next_cursor=next_cursor,
    )


@router.post("", status_code=201)
async def upload(
    request: Request,
    user: CurrentUser,
    db: Database,
    project_id: Annotated[uuid.UUID, Form()],
    kind: Annotated[Kind, Form()],
    title: Annotated[str, Form(min_length=3, max_length=200)],
    file: Annotated[UploadFile, File()],
) -> Created:
    await research.require_edit(db, user, project_id)
    content = await file.read(MAX_BYTES + 1)
    # Uploading with the same kind and title adds a new version.
    document = await db.scalar(
        select(Document).where(
            Document.project_id == project_id,
            Document.kind == kind,
            Document.title == title,
        )
    )
    if document is None:
        document = await documents.new_document(db, project_id, kind, title)
    version = await documents.add_version(
        db, _root(request), document, file.filename or "", content, user.name
    )
    workflow.record_event(
        db,
        project_id,
        "document.uploaded",
        f"{title} (version {version.version_no}) uploaded",
        user.name,
    )
    audit.record(
        db,
        "document.uploaded",
        actor_id=user.id,
        target_type="document",
        target_id=str(document.id),
        details={"version": version.version_no},
    )
    await db.commit()
    return Created(id=document.id)


@router.get("/versions/{version_id}/file")
async def download(
    version_id: uuid.UUID, request: Request, user: CurrentUser, db: Database
) -> FileResponse:
    version = await get_or_404(db, DocumentVersion, version_id)
    document = await get_or_404(db, Document, version.document_id)
    await research.require_view(db, user, document.project_id)
    path = LocalStorage(_root(request)).path(version.storage_key)
    if not path.is_file():
        raise conflict("The file for this record is not available.")
    audit.record(
        db,
        "document.downloaded",
        actor_id=user.id,
        target_type="document_version",
        target_id=str(version.id),
    )
    await db.commit()
    # Always a download: uploaded content is never rendered by the application.
    return FileResponse(
        path, media_type=version.content_type, filename=version.file_name
    )
