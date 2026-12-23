"""Outbound NexNum webhook HMAC-SHA256 verification, routing, and framework adapters."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import time
from collections import OrderedDict
from collections.abc import Callable, Mapping
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .exceptions import WebhookSignatureError
from .models import WebhookEvent

WEBHOOK_SIGNATURE_HEADER = "X-NexNum-Signature"
WEBHOOK_TIMESTAMP_HEADER = "X-NexNum-Timestamp"
WEBHOOK_EVENT_HEADER = "X-NexNum-Event"
WEBHOOK_DELIVERY_ID_HEADER = "X-NexNum-Delivery-ID"
WEBHOOK_DELIVERY_ALIAS_HEADER = "X-NexNum-Delivery"

_HEX_64_RE = re.compile(r"^[a-f0-9]{64}$", re.IGNORECASE)
WebhookHandler = Callable[[WebhookEvent], Any]


def sign_webhook_payload(
    raw_body: bytes | str,
    secret: str,
    *,
    timestamp: int | None = None,
) -> tuple[str, int]:
    """Sign a webhook body using HMAC-SHA256 over `<timestamp>.<rawBody>`.

    Returns `(signature_header, unix_timestamp)`.
    """
    if not secret:
        raise ValueError("Webhook signing secret is required")
    body_bytes = raw_body.encode("utf-8") if isinstance(raw_body, str) else raw_body
    ts = int(time.time()) if timestamp is None else int(timestamp)
    signed = f"{ts}.".encode("ascii") + body_bytes
    digest = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return f"t={ts},v1={digest}", ts


def parse_signature_header(header: str) -> tuple[int, str] | None:
    """Parse `X-NexNum-Signature` formatted as `t=<unix_seconds>,v1=<64-hex>`."""
    if not header or not isinstance(header, str):
        return None
    parts: dict[str, str] = {}
    for segment in header.split(","):
        if "=" not in segment:
            continue
        key, val = segment.split("=", 1)
        parts[key.strip()] = val.strip()
    raw_ts = parts.get("t", "")
    raw_v1 = parts.get("v1", "")
    if not raw_ts.isdigit() or not _HEX_64_RE.match(raw_v1):
        return None
    return int(raw_ts), raw_v1.lower()


def verify_webhook_signature(
    raw_body: bytes | str,
    signature_header: str,
    secret: str,
    *,
    max_drift_seconds: int = 300,
    now_seconds: int | None = None,
) -> bool:
    """Verify an outbound NexNum webhook signature using constant-time comparison."""
    if not secret or not signature_header:
        return False
    parsed = parse_signature_header(signature_header)
    if parsed is None:
        return False
    ts, provided_hex = parsed

    if max_drift_seconds > 0:
        now = int(time.time()) if now_seconds is None else int(now_seconds)
        if abs(now - ts) > max_drift_seconds:
            return False

    body_bytes = raw_body.encode("utf-8") if isinstance(raw_body, str) else raw_body
    signed = f"{ts}.".encode("ascii") + body_bytes
    expected_hex = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_hex, provided_hex)


def get_header_case_insensitive(headers: Mapping[str, str], name: str) -> str:
    """Return header value ignoring HTTP header casing."""
    target = name.lower()
    for key, value in headers.items():
        if key.lower() == target:
            return value
    return ""


def parse_webhook_event(
    raw_body: bytes | str,
    headers: Mapping[str, str],
    secret: str,
    *,
    max_drift_seconds: int = 300,
    now_seconds: int | None = None,
) -> WebhookEvent:
    """Verify signature over `raw_body` and return a typed `WebhookEvent`."""
    sig_header = get_header_case_insensitive(headers, WEBHOOK_SIGNATURE_HEADER)
    if not verify_webhook_signature(
        raw_body,
        sig_header,
        secret,
        max_drift_seconds=max_drift_seconds,
        now_seconds=now_seconds,
    ):
        raise WebhookSignatureError("Invalid or expired X-NexNum-Signature header")

    payload_text = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else raw_body
    try:
        parsed = json.loads(payload_text)
    except json.JSONDecodeError as exc:
        raise WebhookSignatureError(f"Invalid webhook JSON payload: {exc}") from exc
    return WebhookEvent.model_validate(parsed)


class InMemoryDeliveryStore:
    """Bounded LRU store to deduplicate retried `X-NexNum-Delivery-ID` values."""

    def __init__(self, max_size: int = 5000) -> None:
        self._max_size = max(1, max_size)
        self._seen: OrderedDict[str, float] = OrderedDict()

    def seen_or_mark(self, delivery_id: str | None) -> bool:
        """Return True if `delivery_id` was already processed; otherwise mark and return False."""
        if not delivery_id:
            return False
        if delivery_id in self._seen:
            self._seen.move_to_end(delivery_id)
            return True
        self._seen[delivery_id] = time.monotonic()
        while len(self._seen) > self._max_size:
            self._seen.popitem(last=False)
        return False


class WebhookRouter:
    """Decorator-based event dispatcher supporting signature checks and deduplication."""

    def __init__(
        self,
        secret: str,
        *,
        max_drift_seconds: int = 300,
        dedup_store: InMemoryDeliveryStore | None = None,
    ) -> None:
        self.secret = secret
        self.max_drift_seconds = max_drift_seconds
        self.dedup_store = dedup_store if dedup_store is not None else InMemoryDeliveryStore()
        self._handlers: dict[str, list[WebhookHandler]] = {}
        self._fallback: list[WebhookHandler] = []

    def on(self, event_name: str) -> Callable[[WebhookHandler], WebhookHandler]:
        """Register a handler for a specific event (e.g. `sms.received`, `activation.cancelled`)."""

        def _decorator(fn: WebhookHandler) -> WebhookHandler:
            self._handlers.setdefault(event_name, []).append(fn)
            return fn

        return _decorator

    def on_any(self, fn: WebhookHandler) -> WebhookHandler:
        """Register a fallback handler invoked for every verified event."""
        self._fallback.append(fn)
        return fn

    def handle_raw(
        self,
        raw_body: bytes | str,
        headers: Mapping[str, str],
    ) -> tuple[WebhookEvent, bool]:
        """Verify, deduplicate, and dispatch a webhook. Returns `(event, was_duplicate)`."""
        event = parse_webhook_event(
            raw_body,
            headers,
            self.secret,
            max_drift_seconds=self.max_drift_seconds,
        )
        delivery_id = get_header_case_insensitive(
            headers, WEBHOOK_DELIVERY_ID_HEADER
        ) or get_header_case_insensitive(headers, WEBHOOK_DELIVERY_ALIAS_HEADER)
        if self.dedup_store.seen_or_mark(delivery_id):
            return event, True

        for handler in self._handlers.get(event.event, []):
            handler(event)
        for handler in self._fallback:
            handler(event)
        return event, False


def build_stdlib_server(
    router: WebhookRouter,
    *,
    host: str = "127.0.0.1",
    port: int = 3030,
    path: str | None = None,
) -> ThreadingHTTPServer:
    """Create a zero-dependency threaded HTTP webhook server backed by `WebhookRouter`."""

    class _Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            if self.path.rstrip("/") == "/health":
                self._send_json(200, {"ok": True})
                return
            self._send_json(404, {"error": "Not found"})

        def do_POST(self) -> None:
            if path and self.path.split("?", 1)[0].rstrip("/") != path.rstrip("/"):
                self._send_json(404, {"error": "Not found"})
                return
            length = int(self.headers.get("Content-Length", "0") or 0)
            raw_body = self.rfile.read(length)
            header_map = {k: v for k, v in self.headers.items()}
            try:
                event, duplicate = router.handle_raw(raw_body, header_map)
            except WebhookSignatureError as exc:
                self._send_json(401, {"ok": False, "error": str(exc)})
                return
            self._send_json(200, {"ok": True, "event": event.event, "duplicate": duplicate})

        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            encoded = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def log_message(self, format: str, *args: Any) -> None:
            return

    return ThreadingHTTPServer((host, port), _Handler)


def run_webhook_server(
    router: WebhookRouter,
    *,
    host: str = "127.0.0.1",
    port: int = 3030,
    path: str | None = None,
) -> None:
    """Start and run the stdlib threaded webhook receiver until interrupted."""
    server = build_stdlib_server(router, host=host, port=port, path=path)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def create_fastapi_handler(router: WebhookRouter) -> Any:
    """Create a FastAPI route handler that verifies raw bodies via `WebhookRouter`."""
    from fastapi import Request
    from fastapi.responses import JSONResponse

    async def _nexnum_webhook(request: Request) -> JSONResponse:
        raw_body = await request.body()
        headers = dict(request.headers)
        try:
            event, duplicate = router.handle_raw(raw_body, headers)
        except WebhookSignatureError as exc:
            return JSONResponse({"ok": False, "error": str(exc)}, status_code=401)
        return JSONResponse(
            {"ok": True, "event": event.event, "duplicate": duplicate},
            status_code=200,
        )

    # Override stringified annotations from `from __future__ import annotations` so
    # FastAPI resolves the locally imported `Request` and `JSONResponse` classes.
    _nexnum_webhook.__annotations__ = {"request": Request, "return": JSONResponse}
    return _nexnum_webhook


def create_flask_handler(router: WebhookRouter) -> Any:
    """Create a Flask view function that verifies raw bodies via `WebhookRouter`."""
    from flask import jsonify, request

    def _nexnum_webhook() -> Any:
        raw_body = request.get_data(cache=True, as_text=False)
        headers = dict(request.headers)
        try:
            event, duplicate = router.handle_raw(raw_body, headers)
        except WebhookSignatureError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 401
        return jsonify({"ok": True, "event": event.event, "duplicate": duplicate}), 200

    return _nexnum_webhook
