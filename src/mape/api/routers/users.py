"""User management endpoints — ADMIN only.

GET    /v1/users            list the tenant's users
POST   /v1/users            invite a user (google_sub + email + role)
PATCH  /v1/users/{id}       change role
DELETE /v1/users/{id}       deactivate (sessions die too)

Deactivation NEVER deletes: history keeps its authorship.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...security.auth import Role, User
from ...security.rbac import Action
from ..deps import action_user, get_state
from ..state import AppState

router = APIRouter(prefix="/v1/users", tags=["users"])


class UserOut(BaseModel):
    id: int
    email: str
    display_name: str
    role: str
    active: bool


class InviteRequest(BaseModel):
    google_sub: str
    """The invitee's Google subject id (from their Google profile)."""

    email: str
    display_name: str = ""
    role: str = Role.OPERADOR.value


class RolePatch(BaseModel):
    role: str


def _to_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        role=user.role,
        active=user.active,
    )


@router.get("", response_model=list[UserOut])
def list_users(
    admin: User = Depends(action_user(Action.MANAGE_USERS)),
    state: AppState = Depends(get_state),
):
    return [_to_out(u) for u in state.users.list_tenant_users(admin.tenant_id)]


@router.post("", response_model=UserOut, status_code=201)
def invite_user(
    body: InviteRequest,
    admin: User = Depends(action_user(Action.MANAGE_USERS)),
    state: AppState = Depends(get_state),
):
    try:
        user = state.users.create_user(
            tenant_id=admin.tenant_id,
            google_sub=body.google_sub,
            email=body.email,
            display_name=body.display_name,
            role=body.role,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    state.audit.record(
        "user_invited",
        {"email": body.email, "role": body.role},
        user=admin.email, tenant=admin.tenant_id,
    )
    return _to_out(user)


@router.patch("/{user_id}", response_model=UserOut)
def change_role(
    user_id: int,
    body: RolePatch,
    admin: User = Depends(action_user(Action.MANAGE_USERS)),
    state: AppState = Depends(get_state),
):
    try:
        user = state.users.set_role(admin.tenant_id, user_id, body.role)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    state.audit.record(
        "user_role_changed",
        {"target": user_id, "role": body.role},
        user=admin.email, tenant=admin.tenant_id,
    )
    return _to_out(user)


@router.delete("/{user_id}", status_code=200)
def deactivate_user(
    user_id: int,
    admin: User = Depends(action_user(Action.MANAGE_USERS)),
    state: AppState = Depends(get_state),
):
    """Deactivate and kill their sessions — defense in depth."""
    if user_id == admin.id:
        raise HTTPException(
            status_code=422, detail="you cannot deactivate yourself"
        )
    try:
        state.users.deactivate(admin.tenant_id, user_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    killed = state.sessions.revoke_all_for_user(admin.tenant_id, user_id)
    state.audit.record(
        "user_deactivated",
        {"target": user_id, "sessions_killed": killed},
        user=admin.email, tenant=admin.tenant_id,
    )
    return {"deactivated": True, "sessions_killed": killed}
