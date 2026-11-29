"""Who may issue which document, and when."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.authentication.public import Permission, Principal
from app.modules.research import public as research
from app.shared.db import conflict, forbidden


async def require_eligible(
    db: AsyncSession,
    user: Principal,
    project: research.ResearchProject,
    kind: str,
) -> None:
    issuer = Permission.CERTIFICATES_ISSUE in user.permissions
    if kind == "COMPLETION_CERTIFICATE":
        if not issuer:
            raise forbidden()
        if project.status != "COMPLETED":
            raise conflict("The research is not completed.")
        if not project.verified:
            raise conflict("This historical record has not been verified.")
    elif not issuer and not await research.can_edit(db, user, project):
        raise forbidden()
