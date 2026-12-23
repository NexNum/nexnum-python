"""Live Server-Sent Events (SSE) stream using `action=watchStatus`."""

from __future__ import annotations

import sys

from nexnum import NexNumClient


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python examples/03_sse_stream.py <activation_id>")

    activation_id = sys.argv[1]
    with NexNumClient() as client:
        for event in client.watch_status(activation_id, include_keepalives=True):
            if event.is_keepalive:
                print(".", end="", flush=True)
                continue
            print(f"\n[{event.event}] status={event.status} code={event.code} raw={event.raw}")
            if event.is_done or event.is_error:
                break


if __name__ == "__main__":
    main()
