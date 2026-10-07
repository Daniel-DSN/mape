"""Webhook Receiver — ML pushes notifications to us.

In production, ML sends POST requests when events happen (orders,
shipments, items). This receiver:
1. Starts a local HTTP server on a configurable port
2. Receives ML webhook payloads
3. Routes them to a handler (the orchestrator)

The handler uses a closure (not a class attribute) — more reliable
than dynamic class creation with type().
"""

from __future__ import annotations

import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Callable


class WebhookReceiver:
    """HTTP server that receives ML push notifications.

    Usage:
        receiver = WebhookReceiver(
            port=8765,
            router=lambda payload: orchestrator.handle_webhook(payload),
        )
        receiver.start()
        receiver.stop()
    """

    def __init__(
        self,
        port: int = 8765,
        router: Callable[[dict], None] | None = None,
        verifier=None,
    ) -> None:
        """Args:
        verifier: optional ``verify(raw_body, authorization) -> bool``
            (see ``AliexpressWebhookVerifier``). When given, a request
            with a missing/wrong Authorization header is answered 401
            and NEVER reaches the router.
        """
        self._port = port
        self._router = router
        self._verifier = verifier
        self._server: HTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Start the HTTP server in a daemon thread."""
        router = self._router
        verifier = self._verifier

        class _Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(length) if length else b"{}"

                # Answer FAST (the platform demands <500ms) and refuse
                # anything that isn't provably ours BEFORE parsing.
                if verifier is not None and not verifier(
                    body, self.headers.get("Authorization", "")
                ):
                    self.send_response(401)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(b'{"received": false, "reason": "bad signature"}')
                    return

                try:
                    payload = json.loads(body)
                except json.JSONDecodeError:
                    payload = {"raw": body.decode("utf-8", errors="replace")}

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"received": true}')

                if router is not None:
                    try:
                        router(payload)
                    except Exception as exc:
                        # The server answers 200 regardless (AE's
                        # contract) — but a FAILED ROUTING is a sale
                        # that arrived and got lost: it lands in the
                        # log, never in silence.
                        import logging

                        logging.getLogger("mape.webhook").error(
                            "webhook payload routed but FAILED — a sale "
                            "may be lost: %s: %s | payload=%s",
                            type(exc).__name__, exc, str(payload)[:300],
                        )

            def log_message(self, format, *args) -> None:
                pass  # quiet mode

        self._server = HTTPServer(("localhost", self._port), _Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server = None

    @property
    def is_running(self) -> bool:
        return self._server is not None

    @property
    def port(self) -> int:
        return self._port

    def url(self) -> str:
        return f"http://localhost:{self._port}/ml/webhook"
