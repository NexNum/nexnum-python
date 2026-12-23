"""Configuration helpers for NexNum Carrier Wire clients."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

DEFAULT_BASE_URL = "https://nexnum.in"
WIRE_ENDPOINT_PATH = "/stubs/handler_api.php"
AuthMode = Literal["header", "query", "bearer"]


def normalize_base_url(base_url: str) -> str:
    """Strip trailing slashes and reject empty or non-HTTP(S) URLs."""
    cleaned = base_url.strip().rstrip("/")
    if not cleaned or not (cleaned.startswith("https://") or cleaned.startswith("http://")):
        raise ValueError(f"Invalid NexNum base_url: {base_url!r}")
    return cleaned


@dataclass(frozen=True, slots=True)
class ClientConfig:
    """Immutable connection and retry configuration for NexNum clients."""

    api_key: str
    base_url: str = DEFAULT_BASE_URL
    auth_mode: AuthMode = "header"
    timeout: float = 30.0
    sse_timeout: float | None = None
    max_retries: int = 3
    retry_backoff: float = 0.5
    catalog_ttl: float = 120.0
    prices_ttl: float = 10.0
    user_agent: str = "nexnum-python/1.0.0"

    def __post_init__(self) -> None:
        if not self.api_key or not self.api_key.strip():
            raise ValueError(
                "NexNum API key is required. Pass api_key=... or set NEXNUM_API_KEY."
            )
        object.__setattr__(self, "api_key", self.api_key.strip())
        object.__setattr__(self, "base_url", normalize_base_url(self.base_url))
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.timeout <= 0:
            raise ValueError("timeout must be > 0")

    @property
    def wire_url(self) -> str:
        """Absolute URL for the Carrier Wire gateway."""
        return f"{self.base_url}{WIRE_ENDPOINT_PATH}"

    @classmethod
    def from_env(
        cls,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        auth_mode: AuthMode = "header",
        timeout: float = 30.0,
        max_retries: int = 3,
        catalog_ttl: float = 120.0,
        prices_ttl: float = 10.0,
    ) -> ClientConfig:
        """Build a ClientConfig from explicit arguments with environment fallbacks."""
        resolved_key = api_key if api_key is not None else os.getenv("NEXNUM_API_KEY", "")
        resolved_url = (
            base_url
            if base_url is not None
            else os.getenv("NEXNUM_BASE_URL", DEFAULT_BASE_URL)
        )
        return cls(
            api_key=resolved_key,
            base_url=resolved_url,
            auth_mode=auth_mode,
            timeout=timeout,
            max_retries=max_retries,
            catalog_ttl=catalog_ttl,
            prices_ttl=prices_ttl,
        )
