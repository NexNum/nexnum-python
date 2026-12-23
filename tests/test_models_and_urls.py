from __future__ import annotations

from nexnum.urls import is_image_payload, resolve_asset_url, safe_asset_filename


def test_resolve_asset_url_handles_relative_and_absolute() -> None:
    assert (
        resolve_asset_url("/assets/icons/flags/in.svg", "https://nexnum.in")
        == "https://nexnum.in/assets/icons/flags/in.svg"
    )
    assert (
        resolve_asset_url("assets/icons/services/wa.svg", "https://nexnum.in/")
        == "https://nexnum.in/assets/icons/services/wa.svg"
    )
    assert (
        resolve_asset_url("https://cdn.example.com/logo.png", "https://nexnum.in")
        == "https://cdn.example.com/logo.png"
    )
    assert resolve_asset_url(None) is None
    assert resolve_asset_url("   ") is None


def test_safe_asset_filename_prevents_path_traversal() -> None:
    assert (
        safe_asset_filename("../../etc/passwd", "https://nexnum.in/assets/wa.png")
        == "etc-passwd.png"
    )
    assert safe_asset_filename("India", "https://nexnum.in/flags/in.svg?v=2") == "india.svg"
    assert safe_asset_filename("wa", "https://nexnum.in/assets/icons/services/wa") == "wa.svg"
    assert (
        safe_asset_filename(
            "zepto",
            "https://nexnum.in/assets/icons/services/zepto",
            content_type="image/webp",
        )
        == "zepto.webp"
    )


def test_is_image_payload_rejects_html_and_json_fallbacks() -> None:
    assert is_image_payload("image/svg+xml", b"<svg></svg>") is True
    assert is_image_payload("image/png", b"\x89PNG\r\n\x1a\n1234") is True
    assert is_image_payload("text/html; charset=utf-8", b"<html>404</html>") is False
    assert is_image_payload("application/octet-stream", b"<!DOCTYPE html><html>") is False
    assert is_image_payload("application/json", b'{"error":"not found"}') is False
    assert is_image_payload("image/svg+xml", b"") is False
