<div align="center">

<!-- Animated Header -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:101012,50:0F2E2E,100:C6FF00&height=200&section=header&text=NexNum&fontSize=80&fontColor=C6FF00&animation=fadeIn&fontAlignY=35&desc=Official%20Python%20SDK%20%E2%80%A2%20SSE%20Stream%20%E2%80%A2%20HMAC%20Webhooks%20%E2%80%A2%20CLI&descAlignY=55&descSize=18&descColor=ffffff" width="100%" alt="NexNum Python SDK"/>

<!-- Status Badges -->
<p>
<img src="https://img.shields.io/badge/Official_SDK-C6FF00?style=for-the-badge&logo=python&logoColor=black" alt="Official SDK"/>
<img src="https://img.shields.io/badge/Carrier_Wire_v1.0.0-0F2E2E?style=for-the-badge" alt="Carrier Wire"/>
<img src="https://img.shields.io/badge/SSE_%2B_HMAC_Webhooks-3178C6?style=for-the-badge" alt="Realtime"/>
<img src="https://img.shields.io/badge/Strict_mypy-101012?style=for-the-badge" alt="Typed"/>
</p>

<!-- Tech Badges -->
<p>
<img src="https://img.shields.io/badge/Python_3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"/>
<img src="https://img.shields.io/badge/httpx-101012?style=flat-square&logo=python&logoColor=C6FF00" alt="httpx"/>
<img src="https://img.shields.io/badge/Pydantic_v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="Pydantic v2"/>
<img src="https://img.shields.io/badge/FastAPI_Adapter-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI"/>
<img src="https://img.shields.io/badge/Flask_Adapter-000000?style=flat-square&logo=flask&logoColor=white" alt="Flask"/>
<img src="https://img.shields.io/badge/Rich_CLI-0F2E2E?style=flat-square" alt="Rich CLI"/>
<img src="https://img.shields.io/badge/Ruff-D7FF64?style=flat-square&logo=ruff&logoColor=black" alt="Ruff"/>
<img src="https://img.shields.io/badge/pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest"/>
</p>

<!-- Repo Stats -->
<p>
<a href="LICENSE"><img src="https://img.shields.io/github/license/NexNum/nexnum-python?style=flat-square&label=License&labelColor=101012&color=C6FF00" alt="License"/></a>
<a href="https://github.com/NexNum/nexnum-python/stargazers"><img src="https://img.shields.io/github/stars/NexNum/nexnum-python?style=flat-square&label=Stars&labelColor=101012&color=C6FF00" alt="Stars"/></a>
<a href="https://github.com/NexNum/nexnum-python/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/NexNum/nexnum-python/ci.yml?branch=main&style=flat-square&label=CI&labelColor=101012&color=C6FF00" alt="CI"/></a>
<img src="https://img.shields.io/badge/PyPI-v1.0.0_Pending-0F2E2E?style=flat-square&logo=pypi&logoColor=white" alt="PyPI"/>
<img src="https://img.shields.io/badge/PRs-Welcome-C6FF00?style=flat-square&labelColor=101012" alt="PRs Welcome"/>
</p>

<!-- Quick Actions -->
<p>
<a href="#installation--configuration"><img src="https://img.shields.io/badge/Install-101012?style=for-the-badge" alt="Install"/></a>
<a href="#quick-start"><img src="https://img.shields.io/badge/Quick_Start-101012?style=for-the-badge" alt="Quick Start"/></a>
<a href="#carrier-wire-route-reference"><img src="https://img.shields.io/badge/Wire_Routes-101012?style=for-the-badge" alt="Routes"/></a>
<a href="#outbound-webhooks--hmac-sha256"><img src="https://img.shields.io/badge/Webhooks-101012?style=for-the-badge" alt="Webhooks"/></a>
<a href="#cli-reference"><img src="https://img.shields.io/badge/CLI-101012?style=for-the-badge" alt="CLI"/></a>
<a href="https://nexnum.in/en/api-docs"><img src="https://img.shields.io/badge/API_Docs-101012?style=for-the-badge" alt="API Docs"/></a>
</p>

<br/>

**100% Carrier Wire Coverage • Sync + Async `httpx` Clients • Live SSE OTP Streaming • HMAC-SHA256 Webhook Security**

</div>

<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="divider"/>

---

## Table of Contents

- [What is NexNum?](#what-is-nexnum)
- [System Architecture](#system-architecture)
- [Installation & Configuration](#installation--configuration)
- [Quick Start](#quick-start)
- [End-to-End Lifecycle & Data Flow](#end-to-end-lifecycle--data-flow)
- [Carrier Wire Route Reference](#carrier-wire-route-reference)
- [Catalog Enrichment, Logos & Asset Safety](#catalog-enrichment-logos--asset-safety)
- [Real-Time OTP Streaming (SSE)](#real-time-otp-streaming-sse)
- [Outbound Webhooks & HMAC-SHA256](#outbound-webhooks--hmac-sha256)
- [CLI Reference](#cli-reference)
- [Error Hierarchy & Retry Policy](#error-hierarchy--retry-policy)
- [Project Structure](#project-structure)
- [Runnable Examples](#runnable-examples)
- [Development, Testing & Release](#development-testing--release)
- [Security](#security)
- [Documentation & Links](#documentation--links)
- [License](#license)

---

## What is NexNum?

NexNum (`nexnum`) is the **official Python SDK, Server-Sent Events (SSE) streaming client, HMAC-SHA256 webhook verification toolkit, and CLI** for the [NexNum Carrier Wire API](https://nexnum.in/en/api-docs) (`/stubs/handler_api.php`).

Built for production OTP bots, automated QA suites, and enterprise verification pipelines, it covers every Carrier Wire endpoint with strict Pydantic v2 models, zero-bloat core dependencies (`httpx` + `pydantic`), deterministic provider pinning, automatic SSE-to-polling fallback, and constant-time webhook signature verification.

### Core SDK Capabilities

| Feature | Description |
|---------|-------------|
| **Full Carrier Wire Coverage** | All 10 `/stubs/handler_api.php` actions typed end-to-end |
| **Sync & Async Clients** | `NexNumClient` and `AsyncNexNumClient` via `httpx` |
| **Smart `Activation` Wrapper** | Context manager with auto-cancel on error before SMS |
| **Provider Pinning** | Route deterministically by 4-digit pool ID (e.g. `4591`) |
| **Bundles & Rebuy** | Multi-service `service_codes` and prior-number `phone` rebuy |
| **Catalog & Logos** | TTL cache, fuzzy search, `flag_url` / `icon_url`, quote sorting |
| **Live SSE Stream** | `watchStatus` decoder with keepalive & terminal handling |
| **Terminal CLI** | 15 `nexnum` commands with `--json` & optional Rich tables |

### Security & Developer Experience

| Feature | Description |
|---------|-------------|
| **HMAC-SHA256 Verifier** | Constant-time `hmac.compare_digest` over `<t>.<rawBody>` |
| **Replay Drift Guard** | Rejects stale or future timestamps beyond `300s` |
| **Delivery Deduplication** | Bounded LRU `InMemoryDeliveryStore` on `X-NexNum-Delivery-ID` |
| **Framework Adapters** | Zero-dep stdlib HTTP server, FastAPI, and Flask handlers |
| **No Double-Charge Retries** | `getNumber` & `setStatus` never auto-retry on network drops |
| **Safe Icon Downloader** | Rejects HTML/JSON soft-redirect pages & path traversal |
| **Strict Static Typing** | PEP 561 `py.typed` + `mypy --strict` clean (`0` errors) |
| **Zero Bloat Core** | Only `httpx` and `pydantic`; CLI/FastAPI/Flask are extras |

---

## System Architecture

```mermaid
flowchart TB
    subgraph App["Your Application Layer"]
        SYNC["Sync Bot / Script\nNexNumClient"]
        ASYNC["Async Service / Worker\nAsyncNexNumClient"]
        CLI["Terminal / Automation\nnexnum CLI (15 cmds)"]
    end

    subgraph SDK["nexnum Python SDK (v1.0.0)"]
        CFG["ClientConfig\nX-API-Key / Bearer / Query"]
        CAT["CatalogIndex & TTLCache\nCountries • Services • Providers"]
        HTTP["_http Transport\nBounded Retry (Reads Only)"]
        SSE["SseDecoder\nwatchStatus Frame Parser"]
        WH["WebhookRouter\nHMAC-SHA256 + LRU Dedup"]
        ADP["Receivers\nstdlib • FastAPI • Flask"]
    end

    subgraph Gateway["NexNum Platform (https://nexnum.in)"]
        WIRE["Carrier Wire Gateway\n/stubs/handler_api.php"]
        ASSETS["Static Assets\n/assets/icons/{flags,services}"]
        PUSH["NexNum-Webhook/2.0\nHTTPS Port 443 Signed POST"]
    end

    SYNC & ASYNC & CLI --> CFG --> HTTP
    HTTP -->|"HTTPS (JSON / Wire Text)"| WIRE
    CAT --> HTTP
    CAT -->|"is_image_payload()"| ASSETS
    WIRE -->|"text/event-stream\n(2s check, 15s keepalive, 20m TTL)"| SSE
    SSE --> SYNC & ASYNC & CLI
    PUSH -->|"X-NexNum-Signature\nt=<unix>,v1=<hex>"| ADP --> WH
```

---

## Installation & Configuration

### Install

```bash
# Install directly from the official GitHub repository (available now)
pip install "git+https://github.com/NexNum/nexnum-python.git"

# With optional extras
pip install "nexnum[cli] @ git+https://github.com/NexNum/nexnum-python.git"      # Rich tables
pip install "nexnum[fastapi] @ git+https://github.com/NexNum/nexnum-python.git"  # FastAPI adapter
pip install "nexnum[flask] @ git+https://github.com/NexNum/nexnum-python.git"    # Flask adapter
pip install "nexnum[all] @ git+https://github.com/NexNum/nexnum-python.git"      # All extras

# Once v1.0.0 is published to PyPI:
pip install nexnum
pip install "nexnum[all]"
```

### Environment Variables

Generate your API key and configure outbound webhooks under **NexNum Dashboard → Settings → Developers**:

```bash
export NEXNUM_API_KEY="nxn_live_..."
export NEXNUM_WEBHOOK_SECRET="your_64_character_hex_secret"
export NEXNUM_BASE_URL="https://nexnum.in"   # Optional override
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `NEXNUM_API_KEY` | *(required)* | Carrier Wire API key (sent via `X-API-Key` header by default) |
| `NEXNUM_WEBHOOK_SECRET` | *(optional)* | 64-char hex HMAC-SHA256 signing secret for outbound webhooks |
| `NEXNUM_BASE_URL` | `https://nexnum.in` | Target gateway root URL (validated HTTP/HTTPS, trailing slash stripped) |

### Authentication Modes (`ClientConfig`)

| `auth_mode` | Wire Placement | Recommended For |
|-------------|----------------|-----------------|
| `"header"` *(default)* | `X-API-Key: <key>` | Production servers & logs safety |
| `"bearer"` | `Authorization: Bearer <key>` | Standard middleware & proxy stacks |
| `"query"` | `?api_key=<key>` | Legacy compatibility & browser `EventSource` |

---

## Quick Start

### Sync Client (`NexNumClient` + `Activation`)

```python
from nexnum import NexNumClient

with NexNumClient() as client:
    # 1. Check spendable balance
    balance = client.get_balance()
    print(f"Balance: {balance.display} {balance.currency}")

    # 2. Discover enriched quotes (country + service + provider + price + stock + logos)
    quotes = client.get_quotes(country="India", service="Zepto", sort_by="lowest_price")
    best = quotes[0]
    print(
        f"Best: {best.provider_name} ({best.provider_id}) "
        f"| price={best.price} | stock={best.stock} | icon={best.service_icon_url}"
    )

    # 3. Purchase inside a managed context (auto-cancels on unhandled error before SMS)
    with client.activate(
        service=best.service_id,
        country=best.country_id,
        operator=best.provider_id,
        max_price=best.price,
    ) as act:
        print(f"Assigned {act.e164} (id={act.id}, cost={act.cost})")

        # 4. Wait via SSE watchStatus with automatic getStatus polling fallback
        otp = act.wait_for_otp(timeout=300, use_sse=True)
        print(f"OTP: {otp.code} | sender={otp.sender} | sms={otp.full_sms}")

        # 5. Finalize once verified (or call act.retry() for another SMS)
        act.complete()
```

### Async Client (`AsyncNexNumClient`)

```python
import asyncio
from nexnum import AsyncNexNumClient


async def main() -> None:
    async with AsyncNexNumClient() as client:
        balance, providers, quotes = await asyncio.gather(
            client.get_balance(),
            client.get_providers(),
            client.get_quotes(country="India", service="Zepto", sort_by="most_stock"),
        )
        print(f"Balance={balance.display} | Providers={len(providers)} | Quotes={len(quotes)}")

        best = quotes[0]
        async with await client.activate(
            service=best.service_id,
            country=best.country_id,
            operator=best.provider_id,
            max_price=best.price,
        ) as act:
            otp = await act.wait_for_otp(timeout=300, use_sse=True)
            print(f"OTP: {otp.code}")
            await act.complete()


asyncio.run(main())
```

### Provider Pinning, Multi-Service Bundles & Rebuy

```python
from nexnum import NexNumClient

with NexNumClient() as client:
    # Pin a specific 4-digit provider pool (e.g. 4591) with a strict max price cap
    num = client.get_number(service=777, country=22, operator="4591", max_price=10.0)

    # Multi-service bundle on the same physical SIM line
    bundle = client.get_number(
        service="wa",
        country="in",
        service_codes=["wa", "tg"],
        max_price=25.0,
    )

    # Rebuy a previously used number (optional repurchase_of_id linkage)
    rebuy = client.get_number(
        service=777,
        country=22,
        phone=num.phone_number,
        repurchase_of_id=num.activation_id,
    )
```

---

## End-to-End Lifecycle & Data Flow

```mermaid
sequenceDiagram
    participant App as Your App / SDK
    participant Wire as NexNum Carrier Wire
    participant Pool as Carrier Pool (e.g. 4591)
    participant WH as Your Webhook Receiver

    App->>Wire: GET ?action=getBalance&format=json
    Wire-->>App: {"status":"success","balance":150.00,"currency":"POINTS"}

    App->>Wire: GET ?action=getPrices&country=22&service=777&format=json
    Wire-->>App: Per-provider price, cost & live stock matrix

    App->>Wire: GET ?action=getNumber&service=777&country=22&operator=4591
    Wire->>Pool: Reserve physical SIM & escrow wallet balance
    Wire-->>App: {"activationId":"...","phoneNumber":"...","cost":8}

    App->>Wire: GET ?action=watchStatus&id=... (Accept: text/event-stream)
    Wire-->>App: event: status {"status":"STATUS_WAIT_CODE"}
    loop Every 15 seconds while waiting
        Wire-->>App: : keepalive
    end

    Pool-->>Wire: Cellular SMS received & OTP extracted
    par Live SSE Push
        Wire-->>App: event: status {"status":"STATUS_OK","code":"482910"}
        Wire-->>App: event: done {"reason":"terminal"}
    and Signed Outbound Webhook
        Wire->>WH: POST JSON + X-NexNum-Signature (HMAC-SHA256)
        WH->>WH: verify_webhook_signature() + Delivery-ID dedup
        WH-->>Wire: HTTP 200 OK
    end

    App->>Wire: GET ?action=setStatus&id=...&status=6
    Wire-->>App: {"status":"success","message":"ACCESS_ACTIVATION"}
```

```mermaid
stateDiagram-v2
    [*] --> Reserved: getNumber
    Reserved --> Ready: setStatus(1)
    Reserved --> Cancelled: setStatus(8 / -1) / TTL Timeout (auto-refund)
    Ready --> Received: SMS Arrives (STATUS_OK)
    Reserved --> Received: SMS Arrives (STATUS_OK)
    Received --> WaitRetry: setStatus(3) Request Next SMS
    WaitRetry --> Received: Follow-up SMS Arrives
    Received --> Completed: setStatus(6) Finalize
    Cancelled --> [*]
    Completed --> [*]
```

---

## Carrier Wire Route Reference

Every method exists identically on `NexNumClient` (sync) and `AsyncNexNumClient` (async).

| SDK Method | Wire `action` | Key Parameters | Return Model | Retries |
|------------|---------------|----------------|--------------|---------|
| `get_balance()` | `getBalance` | — | `Balance` | Yes |
| `get_countries()` | `getCountriesList` | `use_cache=True` | `list[Country]` | Yes |
| `get_services()` | `getServicesList` | `use_cache=True` | `list[Service]` | Yes |
| `get_providers()` | `getOperatorsList` | `use_cache=True` | `list[Provider]` | Yes |
| `get_catalog()` | *(combined catalog)* | `use_cache=True` | `CatalogIndex` | Yes |
| `get_prices()` | `getPrices` | `country`, `service`, `use_cache` | `PriceMatrix` | Yes |
| `get_quotes()` | `getPrices` + catalog | `country`, `service`, `provider`, `max_price`, `min_stock`, `in_stock_only`, `sort_by` | `list[RouteQuote]` | Yes |
| `download_icons()` | static assets | `output_dir`, `include_countries`, `include_services`, `limit`, `overwrite` | `list[Path]` | No |
| `get_number()` | `getNumber` | `service`, `country`, `operator`, `max_price`, `service_codes`, `phone`, `repurchase_of_id` | `PurchasedNumber` | **No** |
| `activate()` | `getNumber` | same as `get_number()` + `auto_cancel_on_error=True` | `Activation` / `AsyncActivation` | **No** |
| `get_status(id)` | `getStatus` | `activation_id` | `ActivationStatusResponse` | Yes |
| `watch_status(id)` | `watchStatus` (SSE) | `activation_id`, `include_keepalives`, `read_timeout` | `Iterator[SseEvent]` / `AsyncIterator[SseEvent]` | No |
| `wait_for_otp(id)` | `watchStatus` → `getStatus` | `activation_id`, `timeout=300`, `use_sse=True`, `poll_interval=3.0` | `ActivationStatusResponse` | Fallback |
| `set_status(id, code)` | `setStatus` | `1` Ready · `3` Retry · `6` Complete · `8` / `-1` Cancel | `StatusUpdateResult` | **No** |
| `mark_ready(id)` | `setStatus` (`1`) | `activation_id` | `StatusUpdateResult` | **No** |
| `request_retry(id)` | `setStatus` (`3`) | `activation_id` | `StatusUpdateResult` | **No** |
| `complete(id)` | `setStatus` (`6`) | `activation_id` | `StatusUpdateResult` | **No** |
| `cancel(id)` | `setStatus` (`8`) | `activation_id` | `StatusUpdateResult` | **No** |
| `get_active_orders()` | `getNumbersStatus` | — | `dict[str, ActiveOrder]` | Yes |

---

## Catalog Enrichment, Logos & Asset Safety

`CatalogIndex` joins country, service, and provider catalogs with monotonic `TTLCache` (`catalog_ttl=120s`, `prices_ttl=10s`):

```python
from nexnum import NexNumClient

with NexNumClient() as client:
    catalog = client.get_catalog()
    india = catalog.find_country("india")       # ID, code, exact name, or substring
    zepto = catalog.find_service("zepto")       # ID, shortcode, exact name, or substring
    pool = catalog.find_provider("4591")        # 4-digit ID or display name

    quotes = client.get_quotes(
        country=india.id if india else "India",
        service=zepto.id if zepto else "Zepto",
        max_price=25.0,
        min_stock=10,
        sort_by="lowest_price",                 # "lowest_price" | "most_stock" | "provider_name"
    )
    for q in quotes:
        print(q.provider_name, q.provider_id, q.price, q.stock, q.country_flag_url, q.service_icon_url)

    # Safely save valid image/SVG assets locally (skips HTML/JSON soft-redirects)
    saved = client.download_icons("./icons", limit=25)
    print(f"Saved {len(saved)} verified assets")
```

### Asset Safety Guarantees
- `resolve_asset_url()` converts relative gateway paths to absolute HTTPS URLs without altering external URLs.
- `is_image_payload()` rejects empty responses and `text/html` / `application/xhtml+xml` / `application/json` soft-redirect bodies before writing bytes to disk.
- `safe_asset_filename()` strips path traversal sequences (`../../etc/passwd` → `etc-passwd.png`) and infers extensions from the final redirect URL and `Content-Type` header (`.svg`, `.webp`, `.png`, `.jpg`, `.gif`, `.ico`).

> **Note:** On the current live gateway, `getCountriesList` may return slug-based flag paths and `getServicesList` may return extensionless paths. `nexnum` resolves the exact path returned by the server without guessing extensions, and `download_icons()` safely skips any response whose body is not an image/SVG.

---

## Real-Time OTP Streaming (SSE)

`action=watchStatus` opens a persistent `text/event-stream; charset=utf-8` connection:
- Checks activation state roughly every `2s`.
- Emits `: keepalive` comment frames every `15s` while waiting (hidden by default; pass `include_keepalives=True` to observe them).
- Emits `event: status` with JSON payload (`STATUS_WAIT_CODE`, `STATUS_OK`, `STATUS_CANCEL`, `STATUS_TIMEOUT`).
- Emits `event: done` (`{"reason":"terminal"}` or `{"reason":"ttl_expired"}` at the `20m` TTL).
- Emits `event: error` for invalid keys or unknown activation IDs (`BAD_KEY`, `NO_ACTIVATION`).

```python
from nexnum import NexNumClient

with NexNumClient() as client:
    for event in client.watch_status("ACTIVATION_ID", include_keepalives=True):
        if event.is_keepalive:
            print("keepalive")
        elif event.status == "STATUS_OK":
            print(f"OTP={event.code} sender={event.sender} sms={event.full_sms}")
        elif event.is_done or event.is_error:
            print(f"Stream ended: {event.event} -> {event.data}")
            break
```

---

## Outbound Webhooks & HMAC-SHA256

Register up to `10` public HTTPS (port `443`) endpoints in **NexNum Dashboard → Settings → Developers**.

### Delivery Headers

| Header | Example | Description |
|--------|---------|-------------|
| `X-NexNum-Signature` | `t=1798025134,v1=<64-hex>` | HMAC-SHA256 over `<t>.<rawBody>` |
| `X-NexNum-Timestamp` | `1798025134` | Unix seconds checked against `max_drift_seconds=300` |
| `X-NexNum-Event` | `sms.received` | Event identifier |
| `X-NexNum-Delivery-ID` | `<uuid>` | Idempotency key for retry deduplication |
| `User-Agent` | `NexNum-Webhook/2.0` | Sender identifier |

### Supported Events
`sms.received` • `activation.completed` • `activation.cancelled` • `activation.expired` • `balance.low` • `webhook.test`

### Canonical Payload Envelope

```json
{
  "userId": "00000000-0000-4000-8000-000000000000",
  "event": "sms.received",
  "timestamp": "2026-12-23T11:25:32.303Z",
  "data": {
    "activationId": "98472910",
    "phoneNumber": "919876543210",
    "serviceCode": "wa",
    "sender": "WhatsApp",
    "code": "482910",
    "message": "Your WhatsApp code is 482910"
  }
}
```

### Zero-Dependency Receiver (`WebhookRouter` + stdlib)

```python
import os
from nexnum import WebhookEvent, WebhookRouter, run_webhook_server

router = WebhookRouter(os.environ["NEXNUM_WEBHOOK_SECRET"], max_drift_seconds=300)


@router.on("sms.received")
def on_sms(event: WebhookEvent) -> None:
    print(f"OTP {event.otp_code} from {event.sender} on {event.phone_number}")


@router.on("activation.cancelled")
def on_cancelled(event: WebhookEvent) -> None:
    print(f"Refunded activation {event.activation_id}")


run_webhook_server(router, host="127.0.0.1", port=3030, path="/webhooks/nexnum")
```

### FastAPI & Flask Adapters

```python
from fastapi import FastAPI
from nexnum import WebhookRouter, create_fastapi_handler

app = FastAPI()
router = WebhookRouter(os.environ["NEXNUM_WEBHOOK_SECRET"])
app.add_api_route("/webhooks/nexnum", create_fastapi_handler(router), methods=["POST"])
```

```python
from flask import Flask
from nexnum import WebhookRouter, create_flask_handler

app = Flask(__name__)
router = WebhookRouter(os.environ["NEXNUM_WEBHOOK_SECRET"])
app.add_url_rule("/webhooks/nexnum", view_func=create_flask_handler(router), methods=["POST"])
```

> Always verify `X-NexNum-Signature` against the **raw unparsed request body** before calling `json.loads()`. `create_fastapi_handler`, `create_flask_handler`, and `build_stdlib_server` handle raw-body verification, `300s` replay protection, and `X-NexNum-Delivery-ID` deduplication automatically.

---

## CLI Reference

Global flags accepted before any subcommand: `--api-key`, `--base-url`, `--json`, `--version`.

| Command | Example | Description |
|---------|---------|-------------|
| `balance` | `nexnum balance` | Show current spendable wallet balance |
| `countries` | `nexnum countries --search india` | List countries with flag URLs |
| `services` | `nexnum services --search zepto` | List services with logo URLs |
| `providers` | `nexnum providers` | List active provider pools & 4-digit IDs |
| `prices` | `nexnum prices --country India --service Zepto --sort lowest_price --limit 10` | Enriched price/stock quotes |
| `buy` | `nexnum buy --service 777 --country 22 --operator 4591 --max-price 10 --wait` | Purchase number (optional SSE wait) |
| `status` | `nexnum status <activation_id>` | Check activation status and SMS list |
| `watch` | `nexnum watch <activation_id> --keepalives` | Stream live SSE `watchStatus` frames |
| `active` | `nexnum active` | List active orders and latest OTPs |
| `ready` | `nexnum ready <activation_id>` | Mark SIM ready (`status=1`) |
| `retry` | `nexnum retry <activation_id>` | Request next SMS (`status=3`) |
| `complete` | `nexnum complete <activation_id>` | Finalize activation (`status=6`) |
| `cancel` | `nexnum cancel <activation_id>` | Cancel & auto-refund (`status=8`) |
| `download-icons` | `nexnum download-icons --out ./icons --limit 50 --json` | Download verified flags & logos |
| `webhook-listen` | `nexnum webhook-listen --host 127.0.0.1 --port 3030 --secret "$NEXNUM_WEBHOOK_SECRET"` | Run local HMAC-verifying receiver |

---

## Error Hierarchy & Retry Policy

All SDK errors inherit from `NexNumError`. Read-only actions (`getBalance`, catalog, `getPrices`, `getStatus`, `getNumbersStatus`) retry transient `429` / `502` / `503` / `504` and transport errors with bounded jittered backoff (`max_retries=3`). State-mutating actions (`getNumber`, `setStatus`) **never auto-retry** to prevent duplicate charges or conflicting transitions.

| Wire Token | Exception Class | `retryable` | Meaning |
|------------|-----------------|-------------|---------|
| `NO_KEY` | `MissingKeyError` | `False` | No API key provided |
| `BAD_KEY` | `InvalidKeyError` | `False` | Invalid, revoked, or under-scoped key |
| `NO_NUMBERS` | `NoNumbersError` | `False` | No stock matches request or `max_price` |
| `NO_BALANCE` | `InsufficientBalanceError` | `False` | Insufficient wallet balance |
| `BAD_SERVICE` | `BadServiceError` | `False` | Unrecognized service or country ID/code |
| `NO_ACTIVATION` | `ActivationNotFoundError` | `False` | Unknown activation or wrong account |
| `EARLY_CANCEL_DENIED` | `EarlyCancelDeniedError` | `True` | Wait period active before cancellation |
| `BAD_STATUS` | `BadStatusError` | `False` | Invalid state transition |
| `RATE_LIMIT_EXCEEDED` | `RateLimitError` | `True` | Account request or concurrency limit hit |
| `TRY_LATER` | `ServiceUnavailableError` | `True` | Temporarily unavailable |
| `ERROR_SERVICE_UNAVAILABLE` | `ServiceUnavailableError` | `True` | Upstream carrier temporarily unavailable |
| `ERROR_SQL` / `INTERNAL_ERROR` | `ServiceUnavailableError` | `True` | Transient gateway error |
| *(timeout)* | `OtpTimeoutError` | — | `wait_for_otp()` reached timeout |
| *(terminal cancel/timeout)* | `ActivationCancelledError` | — | Activation ended without OTP |
| *(HMAC failure)* | `WebhookSignatureError` | — | Invalid/expired signature or JSON |
| *(HTTP/transport)* | `NexNumNetworkError` | — | Network failure or request timeout |

---

## Project Structure

<details open>
<summary><b>Package Directory Tree</b></summary>

```text
nexnum-python/
├── .github/workflows/
│   ├── ci.yml                  # Python 3.10–3.13: ruff, mypy, pytest, build, twine check
│   └── publish.yml             # Gated check job + PyPI Trusted Publishing on v* tags
├── examples/
│   ├── 01_quickstart.py        # Full lifecycle with Activation context manager
│   ├── 02_catalog_explorer.py  # Countries, services, providers, logos, prices & stock
│   ├── 03_sse_stream.py        # Live watchStatus SSE streaming
│   ├── 04_async_batch.py       # Concurrent AsyncNexNumClient queries
│   ├── 05_bundle_and_rebuy.py  # Multi-service bundles and prior-number rebuy
│   ├── 06_webhook_stdlib.py    # Zero-dependency HMAC webhook server
│   └── 07_webhook_fastapi.py   # Production FastAPI webhook receiver
├── src/nexnum/
│   ├── __init__.py             # Public SDK exports (66 symbols)
│   ├── _http.py                # Auth injection, retry backoff, wire error decoder
│   ├── _version.py             # Single-source package version ("1.0.0")
│   ├── async_client.py         # AsyncNexNumClient & AsyncActivation
│   ├── catalog.py              # CatalogIndex, TTLCache, quote flattening & sorting
│   ├── cli.py                  # 15-command CLI with --json & optional Rich tables
│   ├── client.py               # NexNumClient & Activation
│   ├── config.py               # ClientConfig & AuthMode validation
│   ├── exceptions.py           # Typed exception hierarchy & wire token mapper
│   ├── models.py               # Strict Pydantic v2 models for all routes/SSE/webhooks
│   ├── py.typed                # PEP 561 typing marker
│   ├── sse.py                  # Sync & async SSE frame decoders
│   ├── urls.py                 # Asset URL normalization, payload check, safe filenames
│   └── webhooks.py             # HMAC signer/verifier, LRU dedup, router & adapters
├── tests/
│   ├── test_catalog.py
│   ├── test_cli.py
│   ├── test_client.py
│   ├── test_models_and_urls.py
│   ├── test_sse.py
│   └── test_webhooks.py
├── .env.example
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── pyproject.toml
├── README.md
└── SECURITY.md
```

</details>

---

## Runnable Examples

Run any example after exporting `NEXNUM_API_KEY` (and `NEXNUM_WEBHOOK_SECRET` for webhook examples):

```bash
python examples/01_quickstart.py
python examples/02_catalog_explorer.py
python examples/03_sse_stream.py
python examples/04_async_batch.py
python examples/05_bundle_and_rebuy.py
python examples/06_webhook_stdlib.py
uvicorn examples.07_webhook_fastapi:app --port 3030
```

---

## Development, Testing & Release

```bash
# Editable install with all dev, FastAPI, and Flask dependencies
pip install -e ".[dev,fastapi,flask]"

# Exact CI quality checks
ruff check src tests examples
mypy src/nexnum
pytest

# Build & validate release artifacts
python -m build
twine check --strict dist/*
```

Releases use **PyPI Trusted Publishing** via [`.github/workflows/publish.yml`](.github/workflows/publish.yml):
1. Configure a GitHub Environment named `pypi` on `NexNum/nexnum-python`.
2. Register `NexNum` / `nexnum-python` / `publish.yml` / `pypi` as a Trusted Publisher on `https://pypi.org`.
3. Push a version tag (`git tag v1.0.0 && git push origin v1.0.0`). The workflow runs `ruff`, `mypy`, `pytest`, `build`, and `twine check --strict` before publishing.

---

## Security

- Never commit `NEXNUM_API_KEY`, `NEXNUM_WEBHOOK_SECRET`, or live phone numbers.
- Rotate compromised keys and signing secrets immediately in **Dashboard → Settings → Developers**.
- Report vulnerabilities privately to **support@nx1.in** or **@NexNumSupport** on Telegram — see [`SECURITY.md`](SECURITY.md).

---

## Documentation & Links

### Platform Resources

| Link | Description |
|------|-------------|
| [NexNum Platform](https://nexnum.in) | Main web application & dashboard |
| [Carrier Wire API Docs](https://nexnum.in/en/api-docs) | Interactive console, SSE & webhook reference |
| [OpenAPI 3.1 Schema](https://nexnum.in/openapi.yaml) | Machine-readable gateway schema |
| [Telegram Support](https://t.me/NexNumSupport) | Direct developer & ops support |

### Repository Docs

| Doc | Description |
|-----|-------------|
| [CHANGELOG.md](CHANGELOG.md) | Release history & breaking changes |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Local dev setup, checks & commit conventions |
| [SECURITY.md](SECURITY.md) | Disclosure policy & HMAC best practices |
| [LICENSE](LICENSE) | MIT License text |

---

## License

<div align="center">

<!-- Footer Wave -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:101012,50:0F2E2E,100:C6FF00&height=120&section=footer" width="100%" alt="footer"/>

<br/>

**MIT License** © 2026 NexNum

<br/>

Official Python SDK by [**NexNum**](https://github.com/NexNum)

<br/>

<a href="https://github.com/NexNum/nexnum-python">
<img src="https://img.shields.io/badge/Star_This_Repo-C6FF00?style=for-the-badge&logo=github&logoColor=black" alt="Star"/>
</a>
<a href="https://github.com/NexNum/nexnum-python/fork">
<img src="https://img.shields.io/badge/Fork-101012?style=for-the-badge&logo=github&logoColor=white" alt="Fork"/>
</a>
<a href="https://github.com/NexNum">
<img src="https://img.shields.io/badge/Follow_NexNum-101012?style=for-the-badge&logo=github&logoColor=white" alt="Follow"/>
</a>

<br/><br/>

<sub>If NexNum helps your workflow, consider giving it a star!</sub>

</div>
