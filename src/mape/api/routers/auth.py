"""Auth endpoints — Google login, session lifecycle.

POST /v1/auth/google   {credential}  → session cookie + user
POST /v1/auth/logout                  → revoke
GET  /v1/auth/me                      → who am I
POST /v1/auth/renew                   → extend another 12h
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from ...security.auth import User
from ...security.session_policy import SessionConflictError, open_session_with_policy
from ...security.google_auth import GoogleAuthError
from ..deps import get_current_user, get_state
from ..state import AppState, COOKIE_NAME, DEFAULT_TENANT

router = APIRouter(prefix="/v1/auth", tags=["auth"])


class GoogleLoginRequest(BaseModel):
    credential: str


class UserResponse(BaseModel):
    id: int
    tenant_id: str
    email: str
    display_name: str
    role: str
    session_hours_left: float = 12.0

    @classmethod
    def from_user(cls, user: User, hours_left: float = 12.0) -> "UserResponse":
        return cls(
            id=user.id,
            tenant_id=user.tenant_id,
            email=user.email,
            display_name=user.display_name,
            role=user.role,
            session_hours_left=round(hours_left, 2),
        )


def _set_session_cookie(response: Response, raw_token: str, state: AppState) -> None:
    max_age = int(12 * 3600)
    response.set_cookie(
        key=COOKIE_NAME,
        value=raw_token,
        max_age=max_age,
        httponly=True,
        secure=state.cookie_secure,
        samesite="lax",
        path="/",
    )


@router.post("/google", response_model=UserResponse)
def google_login(
    body: GoogleLoginRequest,
    response: Response,
    request: Request,
    state: AppState = Depends(get_state),
):
    """Verify the Google credential and open a 12h session.

    The FIRST Google identity to touch the system becomes the ADMIN
    (bootstrap). Everyone after must be invited by an admin.
    """
    if state.verifier is None:
        raise HTTPException(
            status_code=503,
            detail="Google auth is not configured (MAPE_GOOGLE_CLIENT_ID)",
        )
    try:
        identity = state.verifier.verify(body.credential)
    except GoogleAuthError as error:
        state.audit.record("login_failed", {"reason": str(error)})
        raise HTTPException(status_code=401, detail=str(error)) from error

    user = state.users.find_by_google_sub(identity.sub)
    if user is None:
        # Bootstrap: first user ever = ADMIN of the default tenant
        try:
            user = state.users.bootstrap_admin(
                DEFAULT_TENANT, identity.sub,
                identity.email, identity.name,
            )
        except ValueError as error:
            # Tenant already has users — nobody invited this Google account
            state.audit.record(
                "login_rejected",
                {"email": identity.email, "reason": "not invited"},
                tenant=DEFAULT_TENANT,
            )
            raise HTTPException(status_code=403, detail=str(error)) from error
        state.audit.record(
            "bootstrap_admin", {"email": identity.email},
            user=identity.email, tenant=user.tenant_id,
        )

    try:
        raw_token, session = open_session_with_policy(
            state.sessions, user, getattr(user, "tier", None)
        )
    except SessionConflictError as exc:
        state.audit.record(
            "session_conflict_refused", {"email": identity.email},
            user=identity.email, tenant=DEFAULT_TENANT,
        )
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    _set_session_cookie(response, raw_token, state)
    hours_left = (session.expires_at - __import__("time").time()) / 3600

    state.audit.record(
        "login", {"method": "google"},
        user=user.email, tenant=user.tenant_id,
    )
    return UserResponse.from_user(user, hours_left)


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
):
    """Revoke the session — the cookie dies with it."""
    raw_token = request.cookies.get(COOKIE_NAME, "")
    state.sessions.logout(raw_token)
    _clear_session_cookie(response, state)
    state.audit.record("logout", user=user.email, tenant=user.tenant_id)
    return {"logged_out": True}


@router.post("/logout-all")
def logout_all(
    request: Request,
    response: Response,
    state: AppState = Depends(get_state),
):
    """Logout without requiring a valid session — clears any cookie."""
    raw_token = request.cookies.get(COOKIE_NAME, "")
    state.sessions.logout(raw_token)
    _clear_session_cookie(response, state)
    return {"logged_out": True}


def _clear_session_cookie(response: Response, state: AppState) -> None:
    """Clear the session cookie with the same attributes it was set with."""
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        secure=state.cookie_secure,
        samesite="lax",
        httponly=True,
    )


@router.get("/me", response_model=UserResponse)
@router.get("/me", response_model=UserResponse)
def whoami(
    request: Request,
    state: AppState = Depends(get_state),
):
    """Who am I — the panel's first call after load."""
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
    hours_left = (session.expires_at - __import__("time").time()) / 3600
    return UserResponse.from_user(user, hours_left)


@router.post("/renew", response_model=UserResponse)
def renew_session(
    request: Request,
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
):
    """Extend the session another full 12h cycle."""
    raw_token = request.cookies.get(COOKIE_NAME, "")
    session = state.sessions.renew(raw_token)
    if session is None:
        raise HTTPException(status_code=401, detail="session expired — login again")
    hours_left = (session.expires_at - __import__("time").time()) / 3600
    return UserResponse.from_user(user, hours_left)
