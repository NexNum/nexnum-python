from __future__ import annotations

from nexnum.catalog import (
    CatalogIndex,
    TTLCache,
    enrich_countries,
    enrich_services,
    flatten_quotes,
)
from nexnum.models import Country, Provider, ProviderPrice, Service, ServicePrice


def test_catalog_enrichment_and_lookups() -> None:
    countries = enrich_countries(
        [
            Country(id=22, name="India", code="in", flagIcon="/assets/icons/flags/in.svg"),
            Country(
                id=187,
                name="United States",
                code="us",
                countryIcon="/assets/icons/flags/us.svg",
            ),
        ],
        "https://nexnum.in",
    )
    services = enrich_services(
        [Service(id=777, name="Zepto", code="zpt", serviceIcon="/assets/icons/services/zepto.svg")],
        "https://nexnum.in",
    )
    providers = [Provider(id="4591", name="NexSms"), Provider(id="6819", name="NexRush")]

    index = CatalogIndex(countries=countries, services=services, providers=providers)
    assert index.find_country("india") is not None
    assert index.find_country("22") == countries[0]
    assert countries[0].flag_url == "https://nexnum.in/assets/icons/flags/in.svg"
    assert index.find_service("zpt") == services[0]
    assert services[0].icon_url == "https://nexnum.in/assets/icons/services/zepto.svg"
    assert index.find_provider("4591") == providers[0]
    assert index.find_provider("nexrush") == providers[1]


def test_flatten_quotes_filters_and_sorts() -> None:
    countries = enrich_countries(
        [Country(id=22, name="India", code="in", flagIcon="/assets/icons/flags/in.svg")],
        "https://nexnum.in",
    )
    services = enrich_services(
        [Service(id=777, name="Zepto", code="zpt", serviceIcon="/assets/icons/services/zepto.svg")],
        "https://nexnum.in",
    )
    providers = [Provider(id="4591", name="NexSms"), Provider(id="6819", name="NexRush")]

    matrix = {
        "22": {
            "777": ServicePrice(
                price=8.0,
                cost=8.0,
                count=60,
                providers={
                    "4591": ProviderPrice(
                        count=50,
                        price=8.0,
                        provider_id="4591",
                        provider_name="NexSms",
                    ),
                    "6819": ProviderPrice(
                        count=10,
                        price=11.0,
                        provider_id="6819",
                        provider_name="NexRush",
                    ),
                },
            )
        }
    }

    by_price = flatten_quotes(matrix, countries=countries, services=services, providers=providers)
    assert [q.provider_id for q in by_price] == ["4591", "6819"]
    assert by_price[0].country_flag_url == "https://nexnum.in/assets/icons/flags/in.svg"

    only_rush = flatten_quotes(
        matrix,
        countries=countries,
        services=services,
        providers=providers,
        provider="NexRush",
    )
    assert len(only_rush) == 1
    assert only_rush[0].price == 11.0

    capped = flatten_quotes(matrix, max_price=9.0, sort_by="most_stock")
    assert len(capped) == 1
    assert capped[0].stock == 50


def test_ttl_cache_roundtrip() -> None:
    cache: TTLCache[str] = TTLCache(ttl_seconds=10.0)
    assert cache.get("k") is None
    cache.set("k", "value")
    assert cache.get("k") == "value"
    cache.clear()
    assert cache.get("k") is None
