"""Pure Server-Sent Events (SSE) parser for `action=watchStatus`."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterator
from typing import Any

from .models import SseEvent


class SseDecoder:
    """Stateful incremental decoder complying with the EventSource wire format."""

    def __init__(self, *, include_keepalives: bool = False) -> None:
        self._include_keepalives = include_keepalives
        self._event_name = "message"
        self._data_lines: list[str] = []

    def feed_line(self, line: str) -> SseEvent | None:
        """Process one decoded line (without trailing newline) and return an event when complete."""
        clean = line.rstrip("\r")
        if clean == "":
            return self.flush()
        if clean.startswith(":"):
            if self._include_keepalives:
                return SseEvent(event="keepalive", data=clean[1:].strip(), raw=clean)
            return None
        if clean.startswith("event:"):
            self._event_name = clean[6:].strip() or "message"
            return None
        if clean.startswith("data:"):
            self._data_lines.append(clean[5:].lstrip(" "))
            return None
        return None

    def flush(self) -> SseEvent | None:
        """Finalize and emit any buffered event frame."""
        if not self._data_lines:
            self._event_name = "message"
            return None
        raw = "\n".join(self._data_lines)
        name = self._event_name
        self._event_name = "message"
        self._data_lines = []
        parsed: dict[str, Any] | str = raw
        try:
            candidate = json.loads(raw)
            if isinstance(candidate, dict):
                parsed = candidate
        except json.JSONDecodeError:
            parsed = raw
        return SseEvent(event=name, data=parsed, raw=raw)


def iter_sse_lines_sync(
    lines: Iterator[str],
    *,
    include_keepalives: bool = False,
) -> Iterator[SseEvent]:
    """Yield parsed SseEvent objects from a synchronous line iterator."""
    decoder = SseDecoder(include_keepalives=include_keepalives)
    for line in lines:
        event = decoder.feed_line(line)
        if event is not None:
            yield event
    tail = decoder.flush()
    if tail is not None:
        yield tail


async def iter_sse_lines_async(
    lines: AsyncIterator[str],
    *,
    include_keepalives: bool = False,
) -> AsyncIterator[SseEvent]:
    """Yield parsed SseEvent objects from an asynchronous line iterator."""
    decoder = SseDecoder(include_keepalives=include_keepalives)
    async for line in lines:
        event = decoder.feed_line(line)
        if event is not None:
            yield event
    tail = decoder.flush()
    if tail is not None:
        yield tail
