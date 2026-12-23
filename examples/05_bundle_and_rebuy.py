"""Multi-service bundle and prior-SIM rebuy examples (supported provider pools)."""

from __future__ import annotations

from nexnum import NexNumClient


def main() -> None:
    with NexNumClient() as client:
        # Multi-service bundle on one physical SIM line:
        bundle = client.get_number(
            service="wa",
            country=22,
            service_codes=["wa", "tg"],
            max_price=25.0,
        )
        print(f"Bundle SIM: {bundle.e164} (id={bundle.activation_id}, cost={bundle.cost})")

        # Rebuy a previously purchased number owned by this account:
        # rebought = client.get_number(
        #     service="wa",
        #     country=22,
        #     phone="919876543210",
        # )


if __name__ == "__main__":
    main()
