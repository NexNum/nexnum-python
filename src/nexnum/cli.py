"""Command-line interface for NexNum Carrier Wire operations and webhook testing."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from typing import Any

from ._version import __version__
from .client import NexNumClient
from .exceptions import NexNumError
from .models import ActivationStatusCode
from .webhooks import WebhookRouter, run_webhook_server


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, default=str))


def _print_table(title: str, columns: list[str], rows: list[list[str]]) -> None:
    try:
        from rich.console import Console
        from rich.table import Table

        table = Table(title=title, show_lines=False)
        for col in columns:
            table.add_column(col)
        for row in rows:
            table.add_row(*row)
        Console().print(table)
    except ImportError:
        print(f"=== {title} ===")
        print("\t".join(columns))
        for row in rows:
            print("\t".join(row))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nexnum",
        description="Official NexNum Carrier Wire CLI (SMS OTP, SSE streaming, HMAC webhooks).",
    )
    parser.add_argument("--version", action="version", version=f"nexnum {__version__}")
    parser.add_argument("--api-key", default=None, help="Overrides NEXNUM_API_KEY")
    parser.add_argument("--base-url", default=None, help="Overrides NEXNUM_BASE_URL")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("balance", help="Show current wallet balance")

    p_countries = sub.add_parser("countries", help="List supported countries with flag URLs")
    p_countries.add_argument("--search", default="", help="Filter by name or code")

    p_services = sub.add_parser("services", help="List supported services with logo URLs")
    p_services.add_argument("--search", default="", help="Filter by name or code")

    sub.add_parser("providers", help="List active provider pools and 4-digit IDs")

    p_quotes = sub.add_parser("prices", help="List enriched route quotes sorted by price/stock")
    p_quotes.add_argument("--country", default=None)
    p_quotes.add_argument("--service", default=None)
    p_quotes.add_argument("--provider", default=None, help="4-digit provider ID or display name")
    p_quotes.add_argument("--max-price", type=float, default=None)
    p_quotes.add_argument(
        "--sort",
        choices=["lowest_price", "most_stock", "provider_name"],
        default="lowest_price",
    )
    p_quotes.add_argument("--limit", type=int, default=25)

    p_buy = sub.add_parser("buy", help="Purchase a virtual SIM number")
    p_buy.add_argument("--service", required=True)
    p_buy.add_argument("--country", required=True)
    p_buy.add_argument("--operator", default=None, help="4-digit provider ID (e.g. 4591)")
    p_buy.add_argument("--max-price", type=float, default=None)
    p_buy.add_argument("--wait", action="store_true", help="Wait for OTP via SSE after purchase")
    p_buy.add_argument("--timeout", type=float, default=300.0)

    p_status = sub.add_parser("status", help="Check activation status and SMS receipts")
    p_status.add_argument("activation_id")

    p_watch = sub.add_parser("watch", help="Stream live OTP updates via SSE watchStatus")
    p_watch.add_argument("activation_id")
    p_watch.add_argument("--keepalives", action="store_true")

    sub.add_parser("active", help="List active orders and received SMS")

    for name, help_text in (
        ("ready", "Mark activation ready (status=1)"),
        ("retry", "Request follow-up SMS (status=3)"),
        ("complete", "Finalize activation (status=6)"),
        ("cancel", "Cancel activation and auto-refund (status=8)"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("activation_id")

    p_icons = sub.add_parser("download-icons", help="Download country flags and service logos")
    p_icons.add_argument("--out", default="./icons")
    p_icons.add_argument("--limit", type=int, default=None)
    p_icons.add_argument("--overwrite", action="store_true")

    p_wh = sub.add_parser("webhook-listen", help="Run local HMAC-verifying webhook receiver")
    p_wh.add_argument("--host", default="127.0.0.1")
    p_wh.add_argument("--port", type=int, default=3030)
    p_wh.add_argument("--secret", default=os.getenv("NEXNUM_WEBHOOK_SECRET", ""))

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "webhook-listen":
        if not args.secret:
            print("Error: pass --secret or set NEXNUM_WEBHOOK_SECRET", file=sys.stderr)
            return 2
        router = WebhookRouter(args.secret)

        @router.on_any
        def _log_event(ev: Any) -> None:
            print(f"[{ev.event}] otp={ev.otp_code or '-'} phone={ev.phone_number or '-'}")
            _print_json(ev.model_dump(by_alias=True, mode="json"))

        print(f"Listening for verified NexNum webhooks on http://{args.host}:{args.port}")
        run_webhook_server(router, host=args.host, port=args.port)
        return 0

    try:
        with NexNumClient(api_key=args.api_key, base_url=args.base_url) as client:
            if args.command == "balance":
                bal = client.get_balance()
                if args.json:
                    _print_json(bal.model_dump())
                else:
                    print(f"{bal.display} {bal.currency}")
                return 0

            if args.command == "countries":
                countries = client.get_countries()
                if args.search:
                    needle = args.search.lower()
                    countries = [
                        c for c in countries if needle in c.name.lower() or needle in c.code.lower()
                    ]
                if args.json:
                    _print_json([c.model_dump() for c in countries])
                else:
                    _print_table(
                        f"Countries ({len(countries)})",
                        ["ID", "Name", "Code", "Flag URL"],
                        [[str(c.id), c.name, c.code, c.flag_url or ""] for c in countries],
                    )
                return 0

            if args.command == "services":
                services = client.get_services()
                if args.search:
                    needle = args.search.lower()
                    services = [
                        s for s in services if needle in s.name.lower() or needle in s.code.lower()
                    ]
                if args.json:
                    _print_json([s.model_dump() for s in services])
                else:
                    _print_table(
                        f"Services ({len(services)})",
                        ["ID", "Name", "Code", "Icon URL"],
                        [[str(s.id), s.name, s.code, s.icon_url or ""] for s in services],
                    )
                return 0

            if args.command == "providers":
                providers = client.get_providers()
                if args.json:
                    _print_json([p.model_dump() for p in providers])
                else:
                    _print_table(
                        f"Providers ({len(providers)})",
                        ["ID", "Name"],
                        [[p.id, p.name] for p in providers],
                    )
                return 0

            if args.command == "prices":
                quotes = client.get_quotes(
                    country=args.country,
                    service=args.service,
                    provider=args.provider,
                    max_price=args.max_price,
                    sort_by=args.sort,
                )[: max(1, args.limit)]
                if args.json:
                    _print_json([q.model_dump() for q in quotes])
                else:
                    _print_table(
                        f"Quotes ({len(quotes)})",
                        ["Country", "Service", "Provider", "ID", "Price", "Stock"],
                        [
                            [
                                q.country_name or str(q.country_id),
                                q.service_name or str(q.service_id),
                                q.provider_name or q.provider_id,
                                q.provider_id,
                                f"{q.price:.2f}",
                                str(q.stock),
                            ]
                            for q in quotes
                        ],
                    )
                return 0

            if args.command == "buy":
                purchased = client.get_number(
                    args.service,
                    args.country,
                    operator=args.operator,
                    max_price=args.max_price,
                )
                if args.json and not args.wait:
                    _print_json(purchased.model_dump(by_alias=True))
                else:
                    print(
                        f"Purchased {purchased.e164} | id={purchased.activation_id} "
                        f"| cost={purchased.cost} | operator={purchased.operator}"
                    )
                if args.wait:
                    otp = client.wait_for_otp(purchased.activation_id, timeout=args.timeout)
                    if args.json:
                        _print_json(otp.model_dump(by_alias=True))
                    else:
                        print(f"OTP: {otp.code} | sender={otp.sender} | sms={otp.full_sms}")
                return 0

            if args.command == "status":
                st = client.get_status(args.activation_id)
                if args.json:
                    _print_json(st.model_dump(by_alias=True))
                else:
                    print(f"{st.status} | code={st.code or '-'} | sms={st.full_sms or '-'}")
                return 0

            if args.command == "watch":
                for ev in client.watch_status(
                    args.activation_id, include_keepalives=args.keepalives
                ):
                    if args.json:
                        _print_json(ev.model_dump())
                    else:
                        print(f"[{ev.event}] {ev.raw}")
                return 0

            if args.command == "active":
                orders = client.get_active_orders()
                if args.json:
                    _print_json({k: v.model_dump(by_alias=True) for k, v in orders.items()})
                else:
                    _print_table(
                        f"Active Orders ({len(orders)})",
                        ["Activation ID", "Phone", "Service", "Country", "Status", "Latest OTP"],
                        [
                            [
                                o.activation_id,
                                o.phone,
                                o.service_name,
                                o.country_name,
                                o.status,
                                o.latest_code or "-",
                            ]
                            for o in orders.values()
                        ],
                    )
                return 0

            status_map = {
                "ready": ActivationStatusCode.READY,
                "retry": ActivationStatusCode.RETRY,
                "complete": ActivationStatusCode.COMPLETE,
                "cancel": ActivationStatusCode.CANCEL,
            }
            if args.command in status_map:
                res = client.set_status(args.activation_id, status_map[args.command])
                if args.json:
                    _print_json(res.model_dump(by_alias=True))
                else:
                    print(f"{res.message} ({args.activation_id})")
                return 0

            if args.command == "download-icons":
                files = client.download_icons(
                    args.out, limit=args.limit, overwrite=args.overwrite
                )
                if args.json:
                    _print_json(
                        {
                            "output": args.out,
                            "count": len(files),
                            "files": [str(p) for p in files],
                        }
                    )
                else:
                    print(f"Downloaded {len(files)} icon(s) to {args.out}")
                return 0

    except (NexNumError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
