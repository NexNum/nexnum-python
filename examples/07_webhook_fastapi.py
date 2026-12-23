"""Production FastAPI webhook receiver with raw-body HMAC verification & deduplication."""

from __future__ import annotations

import os

from fastapi import FastAPI

from nexnum import WebhookEvent, WebhookRouter, create_fastapi_handler

app = FastAPI(title="NexNum Webhook Receiver")
router = WebhookRouter(os.getenv("NEXNUM_WEBHOOK_SECRET", ""))


@router.on("sms.received")
def on_sms(event: WebhookEvent) -> None:
    print(f"Verified OTP {event.otp_code} for {event.phone_number}")


@router.on("balance.low")
def on_low_balance(event: WebhookEvent) -> None:
    print(f"Low balance alert: {event.data}")


app.add_api_route("/webhooks/nexnum", create_fastapi_handler(router), methods=["POST"])
