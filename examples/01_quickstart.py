"""Quickstart: check balance, buy a number, stream OTP via SSE, and finalize."""

from __future__ import annotations

from nexnum import NexNumClient


def main() -> None:
    # Reads NEXNUM_API_KEY (and optional NEXNUM_BASE_URL) from environment.
    with NexNumClient() as client:
        balance = client.get_balance()
        print(f"Balance: {balance.display} {balance.currency}")

        quotes = client.get_quotes(country="India", service="WhatsApp", sort_by="lowest_price")
        if not quotes:
            print("No stock available for WhatsApp in India right now.")
            return

        best = quotes[0]
        print(
            f"Best offer: {best.service_name} ({best.country_name}) via {best.provider_name} "
            f"[{best.provider_id}] — {best.price:.2f} pts ({best.stock} in stock)"
        )

        # Auto-cancels and refunds if an exception occurs before any SMS arrives.
        with client.activate(
            service=best.service_id,
            country=best.country_id,
            operator=best.provider_id,
            max_price=best.price,
        ) as activation:
            print(f"Assigned {activation.e164} (id={activation.id})")
            otp = activation.wait_for_otp(timeout=300, use_sse=True)
            print(f"OTP: {otp.code} | Sender: {otp.sender} | SMS: {otp.full_sms}")
            activation.complete()


if __name__ == "__main__":
    main()
