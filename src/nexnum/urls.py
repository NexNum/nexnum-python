"""URL normalization and safe filesystem naming helpers for NexNum static assets."""

from __future__ import annotations

import re
from urllib.parse import urljoin

from .config import DEFAULT_BASE_URL

_UNSAFE_CHARS_RE = re.compile(r"[^a-zA-Z0-9._-]+")
_CONTENT_TYPE_EXT = {
    "image/svg+xml": ".svg",
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/x-icon": ".ico",
    "image/vnd.microsoft.icon": ".ico",
}
_IMAGE_MAGIC_PREFIXES = (
    b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff",
    b"GIF87a",
    b"GIF89a",
    b"RIFF",
)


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


def is_image_payload(content_type: str | None, content: bytes) -> bool:
    """Return True when an HTTP response body looks like an actual image/SVG asset.

    Rejects empty bodies and HTML/JSON fallback pages returned after soft redirects.
    """
    if not content:
        return False
    mime = (content_type or "").split(";", 1)[0].strip().lower()
    if mime.startswith("image/"):
        return True
    if mime in {"text/html", "application/xhtml+xml", "application/json"}:
        return False
    head = content[:128].lstrip()
    head_lower = head.lower()
    if head_lower.startswith((b"<!doctype html", b"<html", b"{", b"[")):
        return False
    if head_lower.startswith((b"<svg", b"<?xml")):
        return True
    return any(content.startswith(magic) for magic in _IMAGE_MAGIC_PREFIXES) or (
        mime in {"", "application/octet-stream"}
    )


def safe_asset_filename(
    stem: str,
    url: str | None = None,
    default_ext: str = ".svg",
    *,
    content_type: str | None = None,
) -> str:
    """Produce a safe single-segment filename without path traversal risk."""
    sanitized = _UNSAFE_CHARS_RE.sub("-", stem.strip().lower()).strip(".-_") or "asset"
    ext = default_ext
    mime = (content_type or "").split(";", 1)[0].strip().lower()
    if mime in _CONTENT_TYPE_EXT:
        ext = _CONTENT_TYPE_EXT[mime]
    if url:
        tail = url.split("?", 1)[0].split("#", 1)[0].rsplit("/", 1)[-1]
        if "." in tail:
            candidate = "." + tail.rsplit(".", 1)[-1].lower()
            if re.fullmatch(r"\.[a-z0-9]{2,5}", candidate):
                ext = candidate
    return f"{sanitized}{ext}"
