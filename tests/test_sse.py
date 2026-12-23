from __future__ import annotations

import pytest

from nexnum.sse import iter_sse_lines_async, iter_sse_lines_sync


def test_sse_sync_decoder_parses_events_and_keepalives() -> None:
    lines = [
        "event: status",
        'data: {"status":"STATUS_WAIT_CODE","activationId":"123","code":""}',
        "",
        ": keepalive",
        "event: status",
        'data: {"status":"STATUS_OK","activationId":"123","code":"482910","sender":"WhatsApp"}',
        "",
        "event: done",
        'data: {"reason":"terminal"}',
        "",
    ]

    events = list(iter_sse_lines_sync(iter(lines), include_keepalives=True))
    assert len(events) == 4
    assert events[0].status == "STATUS_WAIT_CODE"
    assert events[1].is_keepalive
    assert events[2].status == "STATUS_OK"
    assert events[2].code == "482910"
    assert events[2].sender == "WhatsApp"
    assert events[3].is_done


@pytest.mark.asyncio
async def test_sse_async_decoder_ignores_keepalives_by_default() -> None:
    async def _gen():
        for line in [
            ": keepalive",
            "event: error",
            'data: {"message":"NO_ACTIVATION"}',
            "",
        ]:
            yield line

    events = [ev async for ev in iter_sse_lines_async(_gen())]
    assert len(events) == 1
    assert events[0].is_error
    assert isinstance(events[0].data, dict)
    assert events[0].data["message"] == "NO_ACTIVATION"
