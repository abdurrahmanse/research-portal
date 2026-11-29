import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.infrastructure import outbox
from app.modules.administration import schemas
from app.modules.authentication.dependencies import (
    Accounts,
    Database,
    require_permission,
)
from app.modules.authentication.public import AccountStatus, Permission, Principal

router = APIRouter(prefix="/admin", tags=["administration"])


def _actor(permission: Permission) -> object:
    return Depends(require_permission(permission))


Viewer = Annotated[Principal, _actor(Permission.ACCOUNTS_VIEW)]
Approver = Annotated[Principal, _actor(Permission.ACCOUNTS_APPROVE)]
Suspender = Annotated[Principal, _actor(Permission.ACCOUNTS_SUSPEND)]
Inviter = Annotated[Principal, _actor(Permission.INVITATIONS_MANAGE)]
PageSize = Annotated[int, Query(ge=1, le=100)]


@router.get("/accounts")
async def list_accounts(
    _: Viewer,
    accounts: Accounts,
    status: AccountStatus | None = None,
    cursor: str | None = None,
    limit: PageSize = 25,
) -> schemas.AccountPage:
    items, next_cursor = await accounts.page(status, cursor, limit)
    return schemas.AccountPage(
        items=[schemas.AccountResponse.model_validate(item) for item in items],
        next_cursor=next_cursor,
    )


@router.post("/accounts/{account_id}/approval")
async def approve_account(
    account_id: uuid.UUID,
    body: schemas.ApprovalRequest,
    actor: Approver,
    accounts: Accounts,
) -> schemas.AccountResponse:
    result = await accounts.approve(account_id, body.roles, actor)
    return schemas.AccountResponse.model_validate(result)


@router.post("/accounts/{account_id}/rejection")
async def reject_account(
    account_id: uuid.UUID, actor: Approver, accounts: Accounts
) -> schemas.AccountResponse:
    result = await accounts.reject(account_id, actor)
    return schemas.AccountResponse.model_validate(result)


@router.post("/accounts/{account_id}/suspension")
async def suspend_account(
    account_id: uuid.UUID, actor: Suspender, accounts: Accounts
) -> schemas.AccountResponse:
    result = await accounts.suspend(account_id, actor)
    return schemas.AccountResponse.model_validate(result)


@router.delete("/accounts/{account_id}/suspension")
async def reactivate_account(
    account_id: uuid.UUID, actor: Suspender, accounts: Accounts
) -> schemas.AccountResponse:
    result = await accounts.reactivate(account_id, actor)
    return schemas.AccountResponse.model_validate(result)


@router.put("/accounts/{account_id}/roles")
async def change_roles(
    account_id: uuid.UUID,
    body: schemas.ApprovalRequest,
    actor: Approver,
    accounts: Accounts,
) -> schemas.AccountResponse:
    result = await accounts.change_roles(account_id, body.roles, actor)
    return schemas.AccountResponse.model_validate(result)


@router.get("/email-deliveries")
async def email_deliveries(
    _: Viewer, db: Database, limit: PageSize = 50
) -> list[schemas.DeliveryResponse]:
    """Delivery status only. Message bodies are never readable here."""
    return [
        schemas.DeliveryResponse.model_validate(item)
        for item in await outbox.recent(db, limit)
    ]


@router.get("/invitations")
async def list_invitations(
    _: Inviter,
    accounts: Accounts,
    cursor: str | None = None,
    limit: PageSize = 25,
) -> schemas.InvitationPage:
    items, next_cursor = await accounts.invitation_page(cursor, limit)
    return schemas.InvitationPage(
        items=[schemas.InvitationResponse.model_validate(item) for item in items],
        next_cursor=next_cursor,
    )


@router.post("/invitations", status_code=201)
async def create_invitation(
    body: schemas.InvitationRequest, actor: Inviter, accounts: Accounts
) -> schemas.InvitationResponse:
    result = await accounts.invite(body.email, body.proposed_role, actor)
    return schemas.InvitationResponse.model_validate(result)


@router.delete("/invitations/{invitation_id}", status_code=204)
async def revoke_invitation(
    invitation_id: uuid.UUID, actor: Inviter, accounts: Accounts
) -> None:
    await accounts.revoke_invitation(invitation_id, actor)
