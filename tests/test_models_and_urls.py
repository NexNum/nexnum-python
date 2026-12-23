from __future__ import annotations

from nexnum.urls import resolve_asset_url, safe_asset_filename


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
