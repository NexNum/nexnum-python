"""URL normalization and safe filesystem naming helpers for NexNum static assets."""

from __future__ import annotations

import re
from urllib.parse import urljoin

from .config import DEFAULT_BASE_URL

_UNSAFE_CHARS_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def resolve_asset_url(path: str | None, base_url: str = DEFAULT_BASE_URL) -> str | None:
    """Convert a relative NexNum icon/flag path into an absolute HTTPS URL.

    Leaves already-qualified `http://` and `https://` URLs untouched.
    """
    if not path:
        return None
    cleaned = path.strip()
    if not cleaned:
        return None
    if cleaned.startswith(("https://", "http://")):
        return cleaned
    root = base_url.rstrip("/") + "/"
    return urljoin(root, cleaned.lstrip("/"))


def safe_asset_filename(stem: str, url: str | None = None, default_ext: str = ".svg") -> str:
    """Produce a safe single-segment filename without path traversal risk."""
    sanitized = _UNSAFE_CHARS_RE.sub("-", stem.strip().lower()).strip(".-_") or "asset"
    ext = default_ext
    if url:
        tail = url.split("?", 1)[0].split("#", 1)[0].rsplit("/", 1)[-1]
        if "." in tail:
            candidate = "." + tail.rsplit(".", 1)[-1].lower()
            if re.fullmatch(r"\.[a-z0-9]{2,5}", candidate):
                ext = candidate
    return f"{sanitized}{ext}"
