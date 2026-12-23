"""Catalog explorer: countries, services, providers, logos, prices, and stock sorting."""

from __future__ import annotations

from nexnum import NexNumClient


def main() -> None:
    with NexNumClient() as client:
        catalog = client.get_catalog()
        print(
            f"Loaded {len(catalog.countries)} countries, "
            f"{len(catalog.services)} services, "
            f"{len(catalog.providers)} active providers"
        )

        india = catalog.find_country("India")
        zepto = catalog.find_service("Zepto")
        if india:
            print(f"Country: {india.name} (id={india.id}, code={india.code}) flag={india.flag_url}")
        if zepto:
            print(f"Service: {zepto.name} (id={zepto.id}, code={zepto.code}) icon={zepto.icon_url}")

        for provider in catalog.providers:
            print(f"Provider: {provider.name} -> operator={provider.id}")

        if india and zepto:
            quotes = client.get_quotes(
                country=india.id,
                service=zepto.id,
                in_stock_only=True,
                sort_by="lowest_price",
            )
            for q in quotes:
                print(
                    f"  {q.provider_name} [{q.provider_id}] | "
                    f"price={q.price:.2f} | stock={q.stock} | logo={q.service_icon_url}"
                )


if __name__ == "__main__":
    main()
