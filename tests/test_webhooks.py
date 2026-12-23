from __future__ import annotations

import json
import threading
import time

import httpx
import pytest

from nexnum.exceptions import WebhookSignatureError
from nexnum.webhooks import (
    WEBHOOK_DELIVERY_ID_HEADER,
    WEBHOOK_EVENT_HEADER,
    WEBHOOK_SIGNATURE_HEADER,
    WEBHOOK_TIMESTAMP_HEADER,
    WebhookRouter,
    build_stdlib_server,
    create_fastapi_handler,
    create_flask_handler,
    sign_webhook_payload,
    verify_webhook_signature,
)


SECRET = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"


def _sample_payload(event: str = "sms.received") -> bytes:
    return json.dumps(
        {
            "userId": "a0b1c2d3-e4f5-4678-9012-3456789abcde",
            "event": event,
            "timestamp": "2026-12-23T11:25:32.303Z",
            "data": {
                "activationId": "98472910",
                "phoneNumber": "919876543210",
                "serviceCode": "wa",
                "sender": "WhatsApp",
                "code": "482910",
                "message": "Your WhatsApp code is 482910",
            },
        }
    ).encode("utf-8")


def test_sign_and_verify_webhook_signature() -> None:
    raw = _sample_payload()
    now = int(time.time())
    sig_header, ts = sign_webhook_payload(raw, SECRET, timestamp=now)

    assert ts == now
    assert verify_webhook_signature(raw, sig_header, SECRET, now_seconds=now + 10)
    assert not verify_webhook_signature(raw + b" ", sig_header, SECRET, now_seconds=now)
    assert not verify_webhook_signature(raw, sig_header, "wrong-secret", now_seconds=now)
    assert not verify_webhook_signature(raw, sig_header, SECRET, now_seconds=now + 600)
    assert not verify_webhook_signature(raw, "malformed", SECRET, now_seconds=now)


def test_router_dispatches_once_and_deduplicates_retries() -> None:
    router = WebhookRouter(SECRET)
    seen: list[str | None] = []

    @router.on("sms.received")
    def _on_sms(event):  # type: ignore[no-untyped-def]
        seen.append(event.otp_code)

    raw = _sample_payload()
    sig, ts = sign_webhook_payload(raw, SECRET)
    headers = {
        WEBHOOK_SIGNATURE_HEADER: sig,
        WEBHOOK_TIMESTAMP_HEADER: str(ts),
        WEBHOOK_EVENT_HEADER: "sms.received",
        WEBHOOK_DELIVERY_ID_HEADER: "del-123",
    }

    ev1, dup1 = router.handle_raw(raw, headers)
    ev2, dup2 = router.handle_raw(raw, headers)
    assert ev1.otp_code == "482910"
    assert dup1 is False
    assert ev2.otp_code == "482910"
    assert dup2 is True
    assert seen == ["482910"]

    with pytest.raises(WebhookSignatureError):
        router.handle_raw(raw, {WEBHOOK_SIGNATURE_HEADER: "t=1,v1=deadbeef"})


def test_stdlib_webhook_server_end_to_end() -> None:
    router = WebhookRouter(SECRET)
    server = build_stdlib_server(router, host="127.0.0.1", port=0, path="/webhook")
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        raw = _sample_payload()
        sig, ts = sign_webhook_payload(raw, SECRET)
        ok = httpx.post(
            f"http://127.0.0.1:{port}/webhook",
            content=raw,
            headers={
                "Content-Type": "application/json",
                WEBHOOK_SIGNATURE_HEADER: sig,
                WEBHOOK_TIMESTAMP_HEADER: str(ts),
                WEBHOOK_EVENT_HEADER: "sms.received",
                WEBHOOK_DELIVERY_ID_HEADER: "del-stdlib-1",
            },
        )
        assert ok.status_code == 200
        assert ok.json()["event"] == "sms.received"

        bad = httpx.post(f"http://127.0.0.1:{port}/webhook", content=raw)
        assert bad.status_code == 401
    finally:
        server.shutdown()
        server.server_close()


def test_fastapi_and_flask_adapters() -> None:
    fastapi = pytest.importorskip("fastapi")
    testclient = pytest.importorskip("fastapi.testclient")
    flask = pytest.importorskip("flask")

    raw = _sample_payload()
    sig, ts = sign_webhook_payload(raw, SECRET)
    headers = {
        "Content-Type": "application/json",
        WEBHOOK_SIGNATURE_HEADER: sig,
        WEBHOOK_TIMESTAMP_HEADER: str(ts),
        WEBHOOK_DELIVERY_ID_HEADER: "del-fw-1",
    }

    fa_router = WebhookRouter(SECRET)
    fa_app = fastapi.FastAPI()
    fa_app.add_api_route("/hook", create_fastapi_handler(fa_router), methods=["POST"])
    fa_client = testclient.TestClient(fa_app)
    assert fa_client.post("/hook", content=raw, headers=headers).status_code == 200
    assert fa_client.post("/hook", content=raw).status_code == 401

    fl_router = WebhookRouter(SECRET)
    fl_app = flask.Flask(__name__)
    fl_app.add_url_rule("/hook", view_func=create_flask_handler(fl_router), methods=["POST"])
    fl_client = fl_app.test_client()
    assert fl_client.post("/hook", data=raw, headers=headers).status_code == 200
    assert fl_client.post("/hook", data=raw).status_code == 401
