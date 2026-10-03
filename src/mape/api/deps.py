"""API dependencies — the walls every request passes through.

Order of the walls:
1. Rate limit (middleware — see rate_limit.py)
2. Session cookie → User (401 without a valid session)
3. ROLE wall: require(action) — 403 when the role does not allow
4. TENANT wall: the tenant-scoped repositories (built from the user)
"""

from __future__ import annotations

from fastapi import Depends, HTTPException, Request

from ..security.auth import User
from ..security.rbac import Action, ForbiddenError, require
from .state import AppState, TenantRepos


def get_state(request: Request) -> AppState:
    return request.app.state.mape


def get_current_user(
    request: Request, state: AppState = Depends(get_state)
) -> User:
    """The session wall: cookie → user, or 401."""
    from .state import COOKIE_NAME

    raw_token = request.cookies.get(COOKIE_NAME, "")
    session = state.sessions.resolve(raw_token)
    if session is None:
        raise HTTPException(
            status_code=401,
            detail="no active session — POST /v1/auth/google first",
        )
    user = state.users.get_by_id(session.tenant_id, session.user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="session user is gone")
    return user


def action_user(action: Action):
    """Dependency factory: session wall + role wall in one."""

    def dependency(
        user: User = Depends(get_current_user),
        state: AppState = Depends(get_state),
    ) -> User:
        try:
            require(user, action)
        except ForbiddenError as error:
            state.audit.record(
                "auth_denied",
                {"action": action.value, "reason": error.decision.reason},
                user=user.email, tenant=user.tenant_id,
            )
            raise HTTPException(status_code=403, detail=str(error)) from error
        return user

    return dependency


def get_repos(
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> TenantRepos:
    """The tenant wall: repositories bound to the user's tenant."""
    return state.repos_for(user.tenant_id)
