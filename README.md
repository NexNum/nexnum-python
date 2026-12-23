# NexNum Python SDK (`nexnum`)

Official Python SDK, Server-Sent Events (SSE) streaming client, HMAC-SHA256 webhook verification toolkit, and CLI for the **NexNum Carrier Wire API** (`/stubs/handler_api.php`).

[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Typed](https://img.shields.io/badge/typing-strict%20mypy-blue)](https://mypy-lang.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-C6FF00)](LICENSE)
[![Docs](https://img.shields.io/badge/docs-nexnum.in%2Fapi--docs-0B0F14)](https://nexnum.in/en/api-docs)

---

## Features

- **100% Carrier Wire Coverage** — Every `/stubs/handler_api.php` action: `getBalance`, `getCountriesList`, `getServicesList`, `getOperatorsList`, `getPrices`, `getNumber`, `getStatus`, `watchStatus` (SSE), `setStatus` (`1`, `3`, `6`, `8`, `-1`), and `getNumbersStatus`.
- **Sync & Async Clients** — `NexNumClient` and `AsyncNexNumClient` powered by `httpx` with bounded retry/backoff (never double-retries purchases).
- **Strict Pydantic v2 Models** — Typed responses for every action, SSE frame, and webhook envelope.
- **Catalog Enrichment & Logos** — Absolute country flag and service logo URLs (`flag_url`, `icon_url`), TTL caching, provider/price/stock filtering, fuzzy lookups, and safe local icon downloader.
- **Provider Pinning, Bundles & Rebuy** — Pin routes via deterministic 4-digit provider IDs (e.g. `operator="4591"` for NexSms), request multi-service bundles (`service_codes`), or rebuy prior numbers (`phone`).
- **Smart `Activation` Lifecycle** — `with client.activate(...)` / `async with client.activate(...)` context manager with SSE-first `wait_for_otp()` (automatic polling fallback) and safe auto-cancel on unhandled exceptions before any SMS arrives.
- **Outbound Webhooks & HMAC Security** — Constant-time `X-NexNum-Signature` (`t=<unix>,v1=<hex>`) verifier, 300s replay drift guard, `X-NexNum-Delivery-ID` deduplication store, decorator router, zero-dependency stdlib server, FastAPI adapter, and Flask adapter.
- **CLI Included** — Run `nexnum` commands directly from the terminal with optional Rich tables.

---

## Installation

```bash
# Once published to PyPI:
pip install nexnum

# Optional extras
pip install "nexnum[cli]"       # Rich-formatted CLI tables
pip install "nexnum[fastapi]"   # FastAPI webhook adapter
pip install "nexnum[flask]"     # Flask webhook adapter
pip install "nexnum[all]"       # Everything

# Install directly from GitHub before PyPI release:
pip install "git+https://github.com/FlashTheFire/nexnum-python.git"
```

Set your API key from **NexNum Dashboard → Settings → Developers**:

```bash
export NEXNUM_API_KEY="nxn_live_..."
export NEXNUM_WEBHOOK_SECRET="your_64_char_hex_secret"
```

---

## Architecture

```mermaid
flowchart LR
    App["Your Python App / Bot"] --> SDK["NexNumClient / AsyncNexNumClient"]
    SDK -->|"X-API-Key (HTTPS)"| Wire["/stubs/handler_api.php"]
    Wire -->|"SSE text/event-stream"| SSE["watchStatus (15s keepalive, 20m TTL)"]
    Wire -->|"POST JSON + HMAC-SHA256"| WH["WebhookRouter (stdlib / FastAPI / Flask)"]
    WH --> Verify["verify_webhook_signature + Delivery-ID dedup"]
```

---

## Quickstart (Sync)

```python
from nexnum import NexNumClient

with NexNumClient() as client:
    balance = client.get_balance()
    print(f"Balance: {balance.display} {balance.currency}")

    quotes = client.get_quotes(country="India", service="Zepto", sort_by="lowest_price")
    best = quotes[0]
    print(best.provider_name, best.provider_id, best.price, best.stock, best.service_icon_url)

    with client.activate(
        service=best.service_id,
        country=best.country_id,
        operator=best.provider_id,
        max_price=best.price,
    ) as act:
        print(f"Assigned {act.e164} (id={act.id})")
        otp = act.wait_for_otp(timeout=300, use_sse=True)
        print(f"OTP: {otp.code} from {otp.sender}")
        act.complete()
```

## Quickstart (Async)

```python
import asyncio
from nexnum import AsyncNexNumClient

async def main() -> None:
    async with AsyncNexNumClient() as client:
        bal, quotes = await asyncio.gather(
            client.get_balance(),
            client.get_quotes(country="India", service="WhatsApp"),
        )
        print(bal.display, len(quotes))

asyncio.run(main())
```

---

## Complete Route Reference

| Method | Carrier Wire Action | Returns | Notes |
| --- | --- | --- | --- |
| `get_balance()` | `getBalance` | `Balance` | Current spendable wallet balance |
| `get_countries()` | `getCountriesList` | `list[Country]` | TTL-cached + absolute `flag_url` |
| `get_services()` | `getServicesList` | `list[Service]` | TTL-cached + absolute `icon_url` |
| `get_providers()` | `getOperatorsList` | `list[Provider]` | Active pools & 4-digit IDs |
| `get_prices()` | `getPrices` | `PriceMatrix` | Raw per-country/service/provider matrix |
| `get_quotes()` | `getPrices` + catalog | `list[RouteQuote]` | Enriched, filterable, sortable quotes |
| `download_icons()` | static assets | `list[Path]` | Safe local download of flags & logos |
| `get_number()` | `getNumber` | `PurchasedNumber` | Supports `operator`, `max_price`, `service_codes`, `phone` |
| `activate()` | `getNumber` | `Activation` | Context manager with auto-cancel on error |
| `get_status(id)` | `getStatus` | `ActivationStatusResponse` | Status, extracted OTP, and full `sms[]` |
| `watch_status(id)` | `watchStatus` | `Iterator[SseEvent]` | Live SSE (`2s` check, `15s` keepalive, `20m` TTL) |
| `wait_for_otp(id)` | `watchStatus` → `getStatus` | `ActivationStatusResponse` | SSE-first with automatic polling fallback |
| `set_status(id, code)` | `setStatus` | `StatusUpdateResult` | `1` Ready · `3` Retry · `6` Complete · `8`/`-1` Cancel |
| `get_active_orders()` | `getNumbersStatus` | `dict[str, ActiveOrder]` | Active numbers with parsed SMS receipts |

---

## Outbound Webhooks & HMAC-SHA256 Verification

Configure up to `10` public HTTPS (port `443`) endpoints in **Dashboard → Settings → Developers**.
Every delivery includes:

| Header | Example | Description |
| --- | --- | --- |
| `X-NexNum-Signature` | `t=1798025134,v1=<hex>` | HMAC-SHA256 over `<t>.<rawBody>` |
| `X-NexNum-Timestamp` | `1798025134` | Unix seconds for 300s replay drift guard |
| `X-NexNum-Event` | `sms.received` | Event type (`sms.received`, `activation.completed`, `activation.cancelled`, `activation.expired`, `balance.low`, `webhook.test`) |
| `X-NexNum-Delivery-ID` | UUID | Unique delivery ID for idempotency |
| `User-Agent` | `NexNum-Webhook/2.0` | Sender identifier |

```python
import os
from nexnum import WebhookEvent, WebhookRouter, run_webhook_server

router = WebhookRouter(os.environ["NEXNUM_WEBHOOK_SECRET"])

@router.on("sms.received")
def on_sms(event: WebhookEvent) -> None:
    print(event.otp_code, event.sender, event.phone_number)

run_webhook_server(router, host="127.0.0.1", port=3030)
```

FastAPI and Flask adapters are built in:

```python
from nexnum import create_fastapi_handler, create_flask_handler

app.add_api_route("/webhooks/nexnum", create_fastapi_handler(router), methods=["POST"])
# or Flask:
# flask_app.add_url_rule("/webhooks/nexnum", view_func=create_flask_handler(router), methods=["POST"])
```

---

## CLI Usage

```bash
nexnum balance
nexnum countries --search india
nexnum services --search zepto
nexnum providers
nexnum prices --country India --service Zepto --sort lowest_price
nexnum buy --service 777 --country 22 --operator 4591 --wait
nexnum watch <activation_id> --keepalives
nexnum status <activation_id>
nexnum active
nexnum complete <activation_id>
nexnum cancel <activation_id>
nexnum download-icons --out ./icons --limit 50
nexnum webhook-listen --port 3030 --secret "$NEXNUM_WEBHOOK_SECRET"
```

Pass `--json` on any command for machine-readable output.

---

## Error Hierarchy

| Wire Token | Exception | Retryable |
| --- | --- | --- |
| `NO_KEY` | `MissingKeyError` | No |
| `BAD_KEY` | `InvalidKeyError` | No |
| `NO_NUMBERS` | `NoNumbersError` | No |
| `NO_BALANCE` | `InsufficientBalanceError` | No |
| `BAD_SERVICE` | `BadServiceError` | No |
| `NO_ACTIVATION` | `ActivationNotFoundError` | No |
| `EARLY_CANCEL_DENIED` | `EarlyCancelDeniedError` | Yes |
| `BAD_STATUS` | `BadStatusError` | No |
| `RATE_LIMIT_EXCEEDED` | `RateLimitError` | Yes |
| `ERROR_SERVICE_UNAVAILABLE` | `ServiceUnavailableError` | Yes |

---

## Examples

See [`examples/`](examples/) for runnable end-to-end scripts:
- `01_quickstart.py` — Full lifecycle with `Activation` context manager
- `02_catalog_explorer.py` — Countries, services, providers, logos, prices & stock
- `03_sse_stream.py` — Live `watchStatus` SSE stream
- `04_async_batch.py` — Concurrent `AsyncNexNumClient` requests
- `05_bundle_and_rebuy.py` — Multi-service bundles and rebuy
- `06_webhook_stdlib.py` — Zero-dependency HMAC webhook server
- `07_webhook_fastapi.py` — FastAPI production webhook receiver

---

## License

[MIT](LICENSE) © NexNum
