"""archive module."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.modules.archive import schemas, service
from app.modules.authentication.dependencies import CurrentUser, Database

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
async def search(
    user: CurrentUser,
    db: Database,
    q: Annotated[str, Query(min_length=2, max_length=80)],
) -> schemas.Results:
    """Permission-filtered, including the previews."""
    return await service.search(db, user, q)
