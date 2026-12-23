"""Zero-dependency stdlib webhook receiver verifying `X-NexNum-Signature`."""

from __future__ import annotations

import os

from nexnum import WebhookEvent, WebhookRouter, run_webhook_server


def main() -> None:
    secret = os.environ["NEXNUM_WEBHOOK_SECRET"]
    router = WebhookRouter(secret)

    @router.on("sms.received")
    def handle_sms(event: WebhookEvent) -> None:
        print(
            f"[OTP] {event.otp_code} from {event.sender} "
            f"for {event.phone_number} (activation={event.activation_id})"
        )

    @router.on("activation.completed")
    def handle_completed(event: WebhookEvent) -> None:
        print(f"[COMPLETED] activation={event.activation_id}")

    @router.on("activation.cancelled")
    def handle_cancelled(event: WebhookEvent) -> None:
        print(f"[CANCELLED] activation={event.activation_id} refunded={event.data.get('refunded')}")

    @router.on("activation.expired")
    def handle_expired(event: WebhookEvent) -> None:
        print(f"[EXPIRED] activation={event.activation_id}")

    print("Listening on http://127.0.0.1:3030 ...")
    run_webhook_server(router, host="127.0.0.1", port=3030)


if __name__ == "__main__":
    main()
