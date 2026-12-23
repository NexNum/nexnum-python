"""Catalog TTL cache, logo/flag enrichment, lookup helpers, and route quote sorting."""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Generic, Literal, TypeVar

from .models import Country, PriceMatrix, Provider, RouteQuote, Service
from .urls import resolve_asset_url

T = TypeVar("T")
SortKey = Literal["lowest_price", "most_stock", "provider_name"]


@dataclass(slots=True)
class _CacheEntry(Generic[T]):
    value: T
    expires_at: float


class TTLCache(Generic[T]):
    """Lightweight monotonic-clock TTL cache (not shared across processes)."""

    def __init__(self, ttl_seconds: float) -> None:
        self._ttl = max(0.0, ttl_seconds)
        self._entries: dict[str, _CacheEntry[T]] = {}

    def get(self, key: str) -> T | None:
        entry = self._entries.get(key)
        if entry is None:
            return None
        if time.monotonic() >= entry.expires_at:
            self._entries.pop(key, None)
            return None
        return entry.value

    def set(self, key: str, value: T) -> None:
        if self._ttl <= 0:
            return
        self._entries[key] = _CacheEntry(value=value, expires_at=time.monotonic() + self._ttl)

    def clear(self) -> None:
        self._entries.clear()


def enrich_countries(countries: Sequence[Country], base_url: str) -> list[Country]:
    """Attach canonical absolute `flag_url` values to every Country record."""
    enriched: list[Country] = []
    for item in countries:
        flag = resolve_asset_url(item.flag_icon or item.country_icon, base_url)
        enriched.append(item.model_copy(update={"flag_url": flag}))
    return enriched


def enrich_services(services: Sequence[Service], base_url: str) -> list[Service]:
    """Attach canonical absolute `icon_url` values to every Service record."""
    return [
        item.model_copy(update={"icon_url": resolve_asset_url(item.service_icon, base_url)})
        for item in services
    ]


def flatten_quotes(
    matrix: PriceMatrix,
    *,
    countries: Sequence[Country] = (),
    services: Sequence[Service] = (),
    providers: Sequence[Provider] = (),
    in_stock_only: bool = False,
    max_price: float | None = None,
    min_stock: int | None = None,
    provider: str | None = None,
    sort_by: SortKey = "lowest_price",
) -> list[RouteQuote]:
    """Flatten a `getPrices` matrix into enriched, filterable, sortable `RouteQuote` records."""
    country_by_id = {c.id: c for c in countries}
    service_by_id = {s.id: s for s in services}
    provider_by_id = {p.id: p for p in providers}
    provider_filter = provider.strip().lower() if provider else None

    quotes: list[RouteQuote] = []
    for country_key, svc_map in matrix.items():
        if not country_key.isdigit():
            continue
        country_id = int(country_key)
        country_obj = country_by_id.get(country_id)

        for service_key, info in svc_map.items():
            if not service_key.isdigit():
                continue
            service_id = int(service_key)
            service_obj = service_by_id.get(service_id)

            for prov_id, prov_info in info.providers.items():
                stock = int(prov_info.count)
                price = float(prov_info.price)
                prov_name = (
                    prov_info.provider_name
                    or (provider_by_id[prov_id].name if prov_id in provider_by_id else None)
                )

                if in_stock_only and stock <= 0:
                    continue
                if min_stock is not None and stock < min_stock:
                    continue
                if max_price is not None and price > max_price:
                    continue
                if provider_filter and not (
                    prov_id.lower() == provider_filter
                    or (prov_name and prov_name.lower() == provider_filter)
                ):
                    continue

                quotes.append(
                    RouteQuote(
                        country_id=country_id,
                        country_name=country_obj.name if country_obj else None,
                        country_code=country_obj.code if country_obj else None,
                        country_flag_url=country_obj.flag_url if country_obj else None,
                        service_id=service_id,
                        service_name=service_obj.name if service_obj else None,
                        service_code=service_obj.code if service_obj else None,
                        service_icon_url=service_obj.icon_url if service_obj else None,
                        provider_id=prov_id,
                        provider_name=prov_name,
                        price=price,
                        stock=stock,
                    )
                )

    if sort_by == "most_stock":
        quotes.sort(key=lambda q: (-q.stock, q.price))
    elif sort_by == "provider_name":
        quotes.sort(key=lambda q: ((q.provider_name or q.provider_id).lower(), q.price))
    else:
        quotes.sort(key=lambda q: (q.price, -q.stock))

    return quotes


class CatalogIndex:
    """In-memory lookup index across countries, services, and provider pools."""

    def __init__(
        self,
        *,
        countries: Sequence[Country],
        services: Sequence[Service],
        providers: Sequence[Provider],
    ) -> None:
        self.countries = list(countries)
        self.services = list(services)
        self.providers = list(providers)

    def find_country(self, query: int | str) -> Country | None:
        """Resolve a country by numeric ID, code, exact name, or substring."""
        if isinstance(query, int):
            return next((c for c in self.countries if c.id == query), None)
        needle = query.strip().lower()
        if needle.isdigit():
            target = int(needle)
            return next((c for c in self.countries if c.id == target), None)
        for c in self.countries:
            if c.code.lower() == needle or c.name.lower() == needle:
                return c
        return next((c for c in self.countries if needle in c.name.lower()), None)

    def find_service(self, query: int | str) -> Service | None:
        """Resolve a service by numeric ID, shortcode, exact name, or substring."""
        if isinstance(query, int):
            return next((s for s in self.services if s.id == query), None)
        needle = query.strip().lower()
        if needle.isdigit():
            target = int(needle)
            return next((s for s in self.services if s.id == target), None)
        for s in self.services:
            if s.code.lower() == needle or s.name.lower() == needle:
                return s
        return next((s for s in self.services if needle in s.name.lower()), None)

    def find_provider(self, query: str) -> Provider | None:
        """Resolve an active provider by 4-digit ID or display name."""
        needle = query.strip().lower()
        for p in self.providers:
            if p.id == query.strip() or p.name.lower() == needle:
                return p
        return next((p for p in self.providers if needle in p.name.lower()), None)

    def search_countries(self, query: str) -> list[Country]:
        """Return all countries whose name or code matches `query`."""
        needle = query.strip().lower()
        return [
            c for c in self.countries if needle in c.name.lower() or needle in c.code.lower()
        ]

    def search_services(self, query: str) -> list[Service]:
        """Return all services whose name or code matches `query`."""
        needle = query.strip().lower()
        return [
            s for s in self.services if needle in s.name.lower() or needle in s.code.lower()
        ]
