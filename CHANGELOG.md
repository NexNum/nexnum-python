# Changelog

All notable changes to `nexnum` are documented in this file.
This project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-23

### Added
- Full Carrier Wire (`/stubs/handler_api.php`) coverage: `getBalance`, `getCountriesList`, `getServicesList`, `getOperatorsList`, `getPrices`, `getNumber` (including provider pinning, `maxPrice`, multi-service bundles, and phone rebuy), `getStatus`, `watchStatus` (SSE), `setStatus` (`1`, `3`, `6`, `8`, `-1`), and `getNumbersStatus`.
- Dual synchronous (`NexNumClient`) and asynchronous (`AsyncNexNumClient`) clients powered by `httpx` with retry/backoff and typed Pydantic v2 models.
- High-level `Activation` and `AsyncActivation` context managers with `wait_for_otp()` (SSE-first with automatic polling fallback) and safe auto-cancel on unhandled exception when zero SMS have arrived.
- Catalog enrichment (`CatalogIndex`): TTL caching, canonical logo/flag absolute URLs, price/stock/provider filtering and sorting, fuzzy country/service/provider resolution, and safe icon downloader.
- Outbound webhook toolkit: constant-time `X-NexNum-Signature` (`t=<unix>,v1=<hex>`) HMAC-SHA256 verification, replay drift guard, idempotent delivery-ID deduplication store, event router decorator, zero-dependency stdlib receiver server, FastAPI adapter, and Flask adapter.
- Full `nexnum` CLI with optional Rich table rendering.
- Complete runnable examples, pytest test suite, ruff + mypy configuration, GitHub Actions CI, and PyPI trusted publishing workflow.
