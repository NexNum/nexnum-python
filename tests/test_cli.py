from __future__ import annotations

from nexnum.cli import build_parser, main


def test_cli_parser_exposes_all_commands() -> None:
    parser = build_parser()
    parsed = parser.parse_args(
        ["prices", "--country", "India", "--service", "Zepto", "--sort", "most_stock"]
    )
    assert parsed.command == "prices"
    assert parsed.sort == "most_stock"

    buy_args = parser.parse_args(
        ["buy", "--service", "777", "--country", "22", "--operator", "4591", "--wait"]
    )
    assert buy_args.command == "buy"
    assert buy_args.operator == "4591"
    assert buy_args.wait is True


def test_cli_webhook_listen_requires_secret(capsys, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.delenv("NEXNUM_WEBHOOK_SECRET", raising=False)
    code = main(["webhook-listen"])
    assert code == 2
    assert "NEXNUM_WEBHOOK_SECRET" in capsys.readouterr().err
