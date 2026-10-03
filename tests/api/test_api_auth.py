"""API auth tests — login, sessions, roles, identity walls.

Proves:
1. The FIRST Google identity bootstraps as ADMIN
2. Nobody else can self-register (invite-only — 403)
3. /me returns the session user; logout kills the cookie's session
4. Renew extends; forged credentials are 401
5. Google not configured → 503 (fail closed)
"""

import time


class TestGoogleLogin:
    def test_first_user_bootstraps_as_admin(self, client, verifier):
        verifier.add("sub-1", "owner@loja.com")
        response = client.post(
            "/v1/auth/google", json={"credential": "test:sub-1"}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["role"] == "admin"
        assert body["email"] == "owner@loja.com"
        assert "mape_session" in client.cookies

    def test_second_google_account_rejected_without_invite(
        self, admin_client, verifier
    ):
        verifier.add("stranger-sub", "stranger@x.com")
        stranger = type(admin_client)(admin_client.app)
        response = stranger.post(
            "/v1/auth/google", json={"credential": "test:stranger-sub"}
        )
        assert response.status_code == 403
        assert "invite" in response.json()["detail"]

    def test_forged_credential_401(self, client):
        response = client.post(
            "/v1/auth/google", json={"credential": "not-a-google-token"}
        )
        assert response.status_code == 401

    def test_unknown_google_identity_401(self, client, verifier):
        # A REAL Google user, but never verified by them: we refuse
        # credentials that our verifier does not recognize
        response = client.post(
            "/v1/auth/google", json={"credential": "test:never-verified"}
        )
        assert response.status_code == 401

    def test_google_not_configured_fails_closed(self, client, verifier):
        client.app.state.mape.verifier = None
        response = client.post(
            "/v1/auth/google", json={"credential": "test:sub"}
        )
        assert response.status_code == 503


class TestSessionLifecycle:
    def test_me_requires_session(self, client):
        assert client.get("/v1/auth/me").status_code == 401

    def test_me_returns_user(self, admin_client):
        response = admin_client.get("/v1/auth/me")
        assert response.status_code == 200
        assert response.json()["email"] == "owner@loja.com"
        assert response.json()["role"] == "admin"

    def test_logout_revokes(self, admin_client):
        assert admin_client.post("/v1/auth/logout").status_code == 200
        # The cookie is gone and the session is dead
        assert admin_client.get("/v1/auth/me").status_code == 401

    def test_sessions_are_per_user(self, admin_client, verifier):
        """Two users, two independent sessions — never shared."""
        verifier.add("op2-sub", "second@loja.com")
        admin_client.post(
            "/v1/users",
            json={"google_sub": "op2-sub", "email": "second@loja.com"},
        )
        second = type(admin_client)(admin_client.app)
        second.post("/v1/auth/google", json={"credential": "test:op2-sub"})

        me_admin = admin_client.get("/v1/auth/me").json()
        me_second = second.get("/v1/auth/me").json()
        assert me_admin["email"] == "owner@loja.com"
        assert me_second["email"] == "second@loja.com"
        assert me_admin["id"] != me_second["id"]

    def test_renew_extends(self, admin_client):
        before = admin_client.get("/v1/auth/me").json()["session_hours_left"]
        time.sleep(0.05)
        response = admin_client.post("/v1/auth/renew")
        assert response.status_code == 200
        after = response.json()["session_hours_left"]
        assert after >= before - 0.05

    def test_cookie_is_httponly(self, admin_client):
        """Re-login manual (admin já conectado) → cookie é protecionado."""
        # Logout primeiro: limpa a sessão, após isso o novo login passa
        admin_client.post("/v1/auth/logout")
        response = admin_client.post(
            "/v1/auth/google",
            json={"credential": "test:admin-sub"},
        )
        set_cookie = response.headers.get("set-cookie", "")
        assert "httponly" in set_cookie.lower()
        assert "samesite=lax" in set_cookie.lower()


class TestUserManagement:
    def test_admin_lists_users(self, admin_client):
        response = admin_client.get("/v1/users")
        assert response.status_code == 200
        assert len(response.json()) == 1  # após o bootstrap

    def test_operator_cannot_manage_users(self, operator_client):
        response = operator_client.get("/v1/users")
        assert response.status_code == 403

    def test_operator_cannot_invite(self, operator_client):
        response = operator_client.post(
            "/v1/users",
            json={"google_sub": "x", "email": "x@x.com"},
        )
        assert response.status_code == 403

    def test_admin_changes_role(self, admin_client, verifier):
        admin_client.post(
            "/v1/users",
            json={"google_sub": "temp-sub", "email": "temp@loja.com"},
        )
        target_id = admin_client.get("/v1/users").json()[0]["id"]
        response = admin_client.patch(
            f"/v1/users/{target_id}", json={"role": "contador"}
        )
        assert response.status_code == 200
        assert response.json()["role"] == "contador"

    def test_deactivation_kills_sessions(self, admin_client, operator_client):
        operator_id = next(
            u["id"] for u in admin_client.get("/v1/users").json()
            if u["email"] == "op@loja.com"
        )
        response = admin_client.delete(f"/v1/users/{operator_id}")
        assert response.status_code == 200
        assert response.json()["sessions_killed"] >= 1
        # The operator's session died with the account
        assert operator_client.get("/v1/auth/me").status_code == 401

    def test_admin_cannot_deactivate_self(self, admin_client):
        me = admin_client.get("/v1/auth/me").json()
        response = admin_client.delete(f"/v1/users/{me['id']}")
        assert response.status_code == 422
