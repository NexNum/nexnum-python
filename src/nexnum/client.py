"""Synchronous NexNum Carrier Wire client and high-level Activation helper."""

from __future__ import annotations

import contextlib
import time
from collections.abc import Iterator, Sequence
from pathlib import Path
from types import TracebackType
from typing import Any

import httpx

from ._http import (
    backoff_delay,
    build_headers,
    build_params,
    decode_gateway_response,
    should_retry_status,
)
from .catalog import (
    CatalogIndex,
    SortKey,
    TTLCache,
    enrich_countries,
    enrich_services,
    flatten_quotes,
)
from .config import AuthMode, ClientConfig
from .exceptions import (
    ActivationCancelledError,
    EarlyCancelDeniedError,
    NexNumAPIError,
    NexNumNetworkError,
    OtpTimeoutError,
)
from .models import (
    ActivationStatusCode,
    ActivationStatusResponse,
    ActiveOrder,
    Balance,
    Country,
    PriceMatrix,
    Provider,
    PurchasedNumber,
    RouteQuote,
    Service,
    ServicePrice,
    SseEvent,
    StatusUpdateResult,
)
from .sse import iter_sse_lines_sync
from .urls import is_image_payload, safe_asset_filename


class Activation:
    """High-level lifecycle wrapper around a purchased NexNum virtual number."""

    def __init__(
        self,
        client: NexNumClient,
        purchased: PurchasedNumber,
        *,
        auto_cancel_on_error: bool = True,
    ) -> None:
        self._client = client
        self.purchased = purchased
        self.auto_cancel_on_error = auto_cancel_on_error
        self.received_sms = False
        self.closed = False

    @property
    def id(self) -> str:
        return self.purchased.activation_id

    @property
    def phone_number(self) -> str:
        return self.purchased.phone_number

    @property
    def e164(self) -> str:
        return self.purchased.e164

    @property
    def cost(self) -> float:
        return self.purchased.cost

    def __enter__(self) -> Activation:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if (
            exc_type is not None
            and self.auto_cancel_on_error
            and not self.received_sms
            and not self.closed
        ):
            with contextlib.suppress(EarlyCancelDeniedError, NexNumAPIError, NexNumNetworkError):
                self.cancel()

    def status(self) -> ActivationStatusResponse:
        res = self._client.get_status(self.id)
        if res.is_ok:
            self.received_sms = True
        return res

    def watch(self, *, include_keepalives: bool = False) -> Iterator[SseEvent]:
        for ev in self._client.watch_status(self.id, include_keepalives=include_keepalives):
            if ev.status == "STATUS_OK":
                self.received_sms = True
            yield ev

    def wait_for_otp(
        self,
        *,
        timeout: float = 300.0,
        use_sse: bool = True,
        poll_interval: float = 3.0,
    ) -> ActivationStatusResponse:
        """Wait for an incoming OTP via SSE `watchStatus`, falling back to `getStatus` polling."""
        result = self._client.wait_for_otp(
            self.id,
            timeout=timeout,
            use_sse=use_sse,
            poll_interval=poll_interval,
        )
        if result.is_ok:
            self.received_sms = True
        return result

    def mark_ready(self) -> StatusUpdateResult:
        return self._client.set_status(self.id, ActivationStatusCode.READY)

    def request_retry(self) -> StatusUpdateResult:
        return self._client.set_status(self.id, ActivationStatusCode.RETRY)

    def complete(self) -> StatusUpdateResult:
        res = self._client.set_status(self.id, ActivationStatusCode.COMPLETE)
        self.closed = True
        return res

    def cancel(self) -> StatusUpdateResult:
        res = self._client.set_status(self.id, ActivationStatusCode.CANCEL)
        self.closed = True
        return res


class NexNumClient:
    """Synchronous client covering every NexNum Carrier Wire route."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        auth_mode: AuthMode = "header",
        timeout: float = 30.0,
        max_retries: int = 3,
        catalog_ttl: float = 120.0,
        prices_ttl: float = 10.0,
        config: ClientConfig | None = None,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.config = config or ClientConfig.from_env(
            api_key=api_key,
            base_url=base_url,
            auth_mode=auth_mode,
            timeout=timeout,
            max_retries=max_retries,
            catalog_ttl=catalog_ttl,
            prices_ttl=prices_ttl,
        )
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(
            timeout=httpx.Timeout(self.config.timeout),
            follow_redirects=False,
        )
        self._countries_cache: TTLCache[list[Country]] = TTLCache(self.config.catalog_ttl)
        self._services_cache: TTLCache[list[Service]] = TTLCache(self.config.catalog_ttl)
        self._providers_cache: TTLCache[list[Provider]] = TTLCache(self.config.catalog_ttl)
        self._prices_cache: TTLCache[PriceMatrix] = TTLCache(self.config.prices_ttl)

    def __enter__(self) -> NexNumClient:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying `httpx.Client` if owned by this instance."""
        if self._owns_client:
            self._client.close()

    def clear_cache(self) -> None:
        """Clear all in-memory catalog and price caches."""
        self._countries_cache.clear()
        self._services_cache.clear()
        self._providers_cache.clear()
        self._prices_cache.clear()

    def _request(
        self,
        action: str,
        params: dict[str, Any] | None = None,
        *,
        retryable: bool = True,
        include_json_format: bool = True,
    ) -> Any:
        headers = build_headers(self.config)
        query = build_params(
            self.config, action, params, include_json_format=include_json_format
        )
        attempts = (self.config.max_retries + 1) if retryable else 1

        last_exc: Exception | None = None
        for attempt in range(attempts):
            try:
                response = self._client.get(self.config.wire_url, params=query, headers=headers)
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt + 1 < attempts:
                    time.sleep(backoff_delay(self.config.retry_backoff, attempt))
                    continue
                raise NexNumNetworkError(f"Transport error calling {action}: {exc}") from exc

            if retryable and should_retry_status(response.status_code) and attempt + 1 < attempts:
                time.sleep(backoff_delay(self.config.retry_backoff, attempt))
                continue

            return decode_gateway_response(response)

        raise NexNumNetworkError(f"Request failed calling {action}: {last_exc}")

    # ── Account & Catalog ────────────────────────────────────────────────

    def get_balance(self) -> Balance:
        """Fetch current spendable wallet balance (`action=getBalance`)."""
        data = self._request("getBalance")
        return Balance.model_validate(data)

    def get_countries(self, *, use_cache: bool = True) -> list[Country]:
        """List all supported countries with resolved absolute `flag_url` icons."""
        if use_cache:
            cached = self._countries_cache.get("all")
            if cached is not None:
                return list(cached)
        data = self._request("getCountriesList", include_json_format=False)
        raw_list = data.get("countries", []) if isinstance(data, dict) else []
        countries = enrich_countries(
            [Country.model_validate(item) for item in raw_list],
            self.config.base_url,
        )
        self._countries_cache.set("all", countries)
        return list(countries)

    def get_services(self, *, use_cache: bool = True) -> list[Service]:
        """List all supported services with resolved absolute `icon_url` logos."""
        if use_cache:
            cached = self._services_cache.get("all")
            if cached is not None:
                return list(cached)
        data = self._request("getServicesList", include_json_format=False)
        raw_list = data.get("services", []) if isinstance(data, dict) else []
        services = enrich_services(
            [Service.model_validate(item) for item in raw_list],
            self.config.base_url,
        )
        self._services_cache.set("all", services)
        return list(services)

    def get_providers(self, *, use_cache: bool = True) -> list[Provider]:
        """List active provider pools and their deterministic 4-digit IDs (`getOperatorsList`)."""
        if use_cache:
            cached = self._providers_cache.get("all")
            if cached is not None:
                return list(cached)
        data = self._request("getOperatorsList", include_json_format=False)
        raw_list = data.get("providers", []) if isinstance(data, dict) else []
        providers = [Provider.model_validate(item) for item in raw_list]
        self._providers_cache.set("all", providers)
        return list(providers)

    def get_catalog(self, *, use_cache: bool = True) -> CatalogIndex:
        """Load countries, services, and providers into a single lookup index."""
        return CatalogIndex(
            countries=self.get_countries(use_cache=use_cache),
            services=self.get_services(use_cache=use_cache),
            providers=self.get_providers(use_cache=use_cache),
        )

    def get_prices(
        self,
        *,
        country: int | str | None = None,
        service: int | str | None = None,
        use_cache: bool = True,
    ) -> PriceMatrix:
        """Return live pricing and stock matrix (`action=getPrices`)."""
        cache_key = f"{country or 'all'}:{service or 'all'}"
        if use_cache:
            cached = self._prices_cache.get(cache_key)
            if cached is not None:
                return cached
        raw = self._request(
            "getPrices",
            {"country": country, "service": service},
            include_json_format=False,
        )
        matrix: PriceMatrix = {}
        if isinstance(raw, dict):
            for c_id, svc_map in raw.items():
                if not isinstance(svc_map, dict):
                    continue
                matrix[str(c_id)] = {
                    str(s_id): ServicePrice.model_validate(info)
                    for s_id, info in svc_map.items()
                    if isinstance(info, dict)
                }
        self._prices_cache.set(cache_key, matrix)
        return matrix

    def get_quotes(
        self,
        *,
        country: int | str | None = None,
        service: int | str | None = None,
        provider: str | None = None,
        max_price: float | None = None,
        min_stock: int | None = None,
        in_stock_only: bool = True,
        sort_by: SortKey = "lowest_price",
        use_cache: bool = True,
    ) -> list[RouteQuote]:
        """Return enriched quotes with country flags, service logos, and provider names."""
        catalog = self.get_catalog(use_cache=use_cache)
        resolved_country: int | str | None = country
        resolved_service: int | str | None = service
        if country is not None and not str(country).isdigit():
            found_c = catalog.find_country(country)
            if found_c:
                resolved_country = found_c.id
        if service is not None and not str(service).isdigit():
            found_s = catalog.find_service(service)
            if found_s:
                resolved_service = found_s.id

        matrix = self.get_prices(
            country=resolved_country,
            service=resolved_service,
            use_cache=use_cache,
        )
        return flatten_quotes(
            matrix,
            countries=catalog.countries,
            services=catalog.services,
            providers=catalog.providers,
            in_stock_only=in_stock_only,
            max_price=max_price,
            min_stock=min_stock,
            provider=provider,
            sort_by=sort_by,
        )

    def download_icons(
        self,
        output_dir: str | Path,
        *,
        include_countries: bool = True,
        include_services: bool = True,
        limit: int | None = None,
        overwrite: bool = False,
    ) -> list[Path]:
        """Download country flag and/or service logo assets safely into `output_dir`."""
        target_root = Path(output_dir)
        saved: list[Path] = []
        jobs: list[tuple[str, str, str]] = []

        if include_countries:
            for c in self.get_countries():
                if c.flag_url:
                    jobs.append(("flags", c.code or str(c.id), c.flag_url))
        if include_services:
            for s in self.get_services():
                if s.icon_url:
                    jobs.append(("services", s.code or str(s.id), s.icon_url))

        if limit is not None:
            jobs = jobs[: max(0, limit)]

        for subdir, stem, url in jobs:
            folder = target_root / subdir
            folder.mkdir(parents=True, exist_ok=True)
            dest = folder / safe_asset_filename(stem, url)
            if dest.exists() and not overwrite:
                saved.append(dest)
                continue
            try:
                res = self._client.get(url, follow_redirects=True)
                content_type = res.headers.get("content-type")
                if res.is_success and is_image_payload(content_type, res.content):
                    final_dest = folder / safe_asset_filename(
                        stem,
                        str(res.url),
                        content_type=content_type,
                    )
                    final_dest.write_bytes(res.content)
                    saved.append(final_dest)
            except httpx.HTTPError:
                continue
        return saved

    # ── Purchase & Lifecycle ─────────────────────────────────────────────

    def get_number(
        self,
        service: int | str,
        country: int | str,
        *,
        operator: str | None = None,
        max_price: float | None = None,
        service_codes: Sequence[str] | None = None,
        phone: str | None = None,
        repurchase_of_id: str | None = None,
    ) -> PurchasedNumber:
        """Purchase a virtual SIM number (`action=getNumber`).

        Never auto-retries on transient network errors to avoid duplicate charges.
        """
        params: dict[str, Any] = {
            "service": service,
            "country": country,
            "operator": operator,
            "maxPrice": max_price,
            "serviceCodes": ",".join(service_codes) if service_codes else None,
            "phone": phone,
            "repurchaseOfId": repurchase_of_id,
        }
        data = self._request("getNumber", params, retryable=False)
        return PurchasedNumber.model_validate(data)

    def activate(
        self,
        service: int | str,
        country: int | str,
        *,
        operator: str | None = None,
        max_price: float | None = None,
        service_codes: Sequence[str] | None = None,
        phone: str | None = None,
        repurchase_of_id: str | None = None,
        auto_cancel_on_error: bool = True,
    ) -> Activation:
        """Purchase a number and return an `Activation` context manager."""
        purchased = self.get_number(
            service,
            country,
            operator=operator,
            max_price=max_price,
            service_codes=service_codes,
            phone=phone,
            repurchase_of_id=repurchase_of_id,
        )
        return Activation(self, purchased, auto_cancel_on_error=auto_cancel_on_error)

    def get_status(self, activation_id: str) -> ActivationStatusResponse:
        """Fetch current activation state and received SMS receipts (`action=getStatus`)."""
        data = self._request("getStatus", {"id": activation_id})
        return ActivationStatusResponse.model_validate(data)

    def set_status(
        self,
        activation_id: str,
        status: ActivationStatusCode | int,
    ) -> StatusUpdateResult:
        """Transition activation state (`1` Ready, `3` Retry, `6` Complete, `8`/`-1` Cancel)."""
        data = self._request(
            "setStatus",
            {"id": activation_id, "status": int(status)},
            retryable=False,
        )
        return StatusUpdateResult.model_validate(data)

    def mark_ready(self, activation_id: str) -> StatusUpdateResult:
        return self.set_status(activation_id, ActivationStatusCode.READY)

    def request_retry(self, activation_id: str) -> StatusUpdateResult:
        return self.set_status(activation_id, ActivationStatusCode.RETRY)

    def complete(self, activation_id: str) -> StatusUpdateResult:
        return self.set_status(activation_id, ActivationStatusCode.COMPLETE)

    def cancel(self, activation_id: str) -> StatusUpdateResult:
        return self.set_status(activation_id, ActivationStatusCode.CANCEL)

    def get_active_orders(self) -> dict[str, ActiveOrder]:
        """List currently active numbers and parsed SMS receipts (`action=getNumbersStatus`)."""
        raw = self._request("getNumbersStatus", include_json_format=False)
        out: dict[str, ActiveOrder] = {}
        if isinstance(raw, dict):
            for act_id, payload in raw.items():
                if isinstance(payload, dict):
                    out[str(act_id)] = ActiveOrder.model_validate(
                        {"activation_id": str(act_id), **payload}
                    )
        return out

    # ── SSE Stream & Smart Wait ──────────────────────────────────────────

    def watch_status(
        self,
        activation_id: str,
        *,
        include_keepalives: bool = False,
        read_timeout: float = 35.0,
    ) -> Iterator[SseEvent]:
        """Stream live Server-Sent Events from `action=watchStatus`."""
        headers = build_headers(self.config, accept="text/event-stream")
        params = build_params(
            self.config,
            "watchStatus",
            {"id": activation_id},
            include_json_format=False,
        )
        timeout = httpx.Timeout(
            connect=self.config.timeout,
            read=read_timeout,
            write=10.0,
            pool=10.0,
        )
        try:
            with self._client.stream(
                "GET",
                self.config.wire_url,
                params=params,
                headers=headers,
                timeout=timeout,
            ) as response:
                if response.status_code >= 400:
                    response.read()
                    decode_gateway_response(response)
                yield from iter_sse_lines_sync(
                    response.iter_lines(),
                    include_keepalives=include_keepalives,
                )
        except httpx.HTTPError as exc:
            raise NexNumNetworkError(f"SSE stream error for {activation_id}: {exc}") from exc

    def wait_for_otp(
        self,
        activation_id: str,
        *,
        timeout: float = 300.0,
        use_sse: bool = True,
        poll_interval: float = 3.0,
    ) -> ActivationStatusResponse:
        """Wait for OTP arrival using SSE `watchStatus` with automatic polling fallback."""
        deadline = time.monotonic() + max(1.0, timeout)

        if use_sse:
            while time.monotonic() < deadline:
                remaining = deadline - time.monotonic()
                read_timeout = min(35.0, max(2.0, remaining))
                try:
                    for event in self.watch_status(activation_id, read_timeout=read_timeout):
                        if event.is_error:
                            msg = (
                                event.data.get("message", "BAD_KEY")
                                if isinstance(event.data, dict)
                                else str(event.data)
                            )
                            raise NexNumAPIError(str(msg), str(msg), raw=event.data)
                        if event.event == "status":
                            if event.status == "STATUS_OK" and event.code:
                                return self.get_status(activation_id)
                            if event.status in {"STATUS_CANCEL", "STATUS_TIMEOUT"}:
                                raise ActivationCancelledError(event.status, activation_id)
                        if event.is_done:
                            return self.get_status(activation_id)
                except NexNumNetworkError:
                    break

        while time.monotonic() < deadline:
            res = self.get_status(activation_id)
            if res.is_ok:
                return res
            if res.status in {"STATUS_CANCEL", "STATUS_TIMEOUT"}:
                raise ActivationCancelledError(res.status, activation_id)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(poll_interval, remaining))

        raise OtpTimeoutError(f"Timed out after {timeout:.0f}s waiting for OTP on {activation_id}")


def default_client_from_env() -> NexNumClient:
    """Convenience constructor reading `NEXNUM_API_KEY` and `NEXNUM_BASE_URL`."""
    return NexNumClient()
