"""Shared request building, auth injection, and error parsing helpers."""

from __future__ import annotations

import json
import random
from typing import Any

import httpx

from .config import ClientConfig
from .exceptions import NexNumAPIError, raise_for_wire_error

KNOWN_WIRE_PREFIXES = (
    "NO_KEY",
    "BAD_KEY",
    "NO_NUMBERS",
    "NO_BALANCE",
    "BAD_SERVICE",
    "NO_ACTIVATION",
    "EARLY_CANCEL_DENIED",
    "BAD_STATUS",
    "RATE_LIMIT_EXCEEDED",
    "ERROR_SERVICE_UNAVAILABLE",
    "ERROR_SQL",
    "TRY_LATER",
    "INTERNAL_ERROR",
)


def build_headers(config: ClientConfig, *, accept: str = "application/json") -> dict[str, str]:
    """Build standard request headers with configured authentication mode."""
    headers: dict[str, str] = {
        "Accept": accept,
        "User-Agent": config.user_agent,
    }
    if config.auth_mode == "header":
        headers["X-API-Key"] = config.api_key
    elif config.auth_mode == "bearer":
        headers["Authorization"] = f"Bearer {config.api_key}"
    return headers


def build_params(
    config: ClientConfig,
    action: str,
    extra: dict[str, Any] | None = None,
    *,
    include_json_format: bool = True,
) -> dict[str, str]:
    """Assemble query parameters for a Carrier Wire call."""
    params: dict[str, str] = {"action": action}
    if config.auth_mode == "query":
        params["api_key"] = config.api_key
    if include_json_format:
        params["format"] = "json"
    if extra:
        for key, value in extra.items():
            if value is None or value == "":
                continue
            params[key] = str(value)
    return params


def backoff_delay(base: float, attempt: int) -> float:
    """Compute bounded exponential backoff delay with small jitter."""
    cap = 8.0
    raw = min(cap, base * (2**attempt))
    return float(raw + random.uniform(0.0, raw * 0.25))


def should_retry_status(status_code: int) -> bool:
    """Return True for transient gateway HTTP status codes."""
    return status_code in {429, 502, 503, 504}


def decode_gateway_response(response: httpx.Response) -> Any:
    """Parse a Carrier Wire JSON or plain-text response and raise typed errors."""
    text = response.text.strip()
    data: Any = None
    try:
        data = response.json()
    except json.JSONDecodeError:
        data = None

    if isinstance(data, dict):
        status_val = str(data.get("status", "")).lower()
        error_code = data.get("code") or data.get("error") or data.get("msg")
        if status_val in {"error", "false"} and error_code:
            raise raise_for_wire_error(
                str(error_code),
                str(data.get("message") or data.get("msg") or error_code),
                http_status=response.status_code,
                raw=data,
            )
        if response.status_code >= 400:
            code = str(error_code or f"HTTP_{response.status_code}")
            raise raise_for_wire_error(
                code,
                str(data.get("message") or text or code),
                http_status=response.status_code,
                raw=data,
            )
        return data

    if text:
        head = text.split(":", 1)[0].strip().upper()
        if head in KNOWN_WIRE_PREFIXES:
            detail = text.split(":", 1)[1].strip() if ":" in text else None
            raise raise_for_wire_error(
                head,
                detail or head,
                http_status=response.status_code,
                raw=text,
            )

    if response.status_code >= 400:
        raise NexNumAPIError(
            f"HTTP_{response.status_code}",
            text or f"Gateway returned HTTP {response.status_code}",
            http_status=response.status_code,
            retryable=should_retry_status(response.status_code),
            raw=text,
        )
    return text
