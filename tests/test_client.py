from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from nexnum import (
    AsyncNexNumClient,
    InvalidKeyError,
    NexNumClient,
    NoNumbersError,
)


def _mock_handler(request: httpx.Request) -> httpx.Response:
    params = dict(request.url.params)
    action = params.get("action")

    if request.url.path.endswith("html-fallback.svg"):
        return httpx.Response(
            200,
            headers={"content-type": "text/html; charset=utf-8"},
            content=b"<!DOCTYPE html><html><body>Not found</body></html>",
        )
    if request.url.path.endswith(".svg"):
        return httpx.Response(
            200,
            headers={"content-type": "image/svg+xml"},
            content=b"<svg></svg>",
        )

    if action == "getBalance":
        return httpx.Response(
            200,
            json={
                "status": "success",
                "balance": 150.25,
                "currency": "POINTS",
                "display": "150.25",
            },
        )
    if action == "getCountriesList":
        return httpx.Response(
            200,
            json={
                "countries": [
                    {
                        "id": 22,
                        "name": "India",
                        "code": "in",
                        "flagIcon": "/assets/icons/flags/in.svg",
                    }
                ]
            },
        )
    if action == "getServicesList":
        return httpx.Response(
            200,
            json={
                "services": [
                    {
                        "id": 777,
                        "name": "Zepto",
                        "code": "zpt",
                        "serviceIcon": "/assets/icons/services/zepto.svg",
                    }
                ]
            },
        )
    if action == "getOperatorsList":
        return httpx.Response(200, json={"providers": [{"id": "4591", "name": "NexSms"}]})
    if action == "getPrices":
        return httpx.Response(
            200,
            json={
                "22": {
                    "777": {
                        "price": 8.0,
                        "cost": 8.0,
                        "count": 50,
                        "providers": {
                            "4591": {
                                "count": 50,
                                "price": 8.0,
                                "provider_id": "4591",
                                "provider_name": "NexSms",
                            }
                        },
                    }
                }
            },
        )
    if action == "getNumber":
        if params.get("service") == "0":
            return httpx.Response(
                200,
                json={"status": "error", "code": "NO_NUMBERS", "message": "Empty"},
            )
        return httpx.Response(
            200,
            json={
                "status": "success",
                "activationId": "act_999",
                "phoneNumber": "919876543210",
                "country": 22,
                "service": 777,
                "operator": params.get("operator", "any"),
                "cost": 8.0,
            },
        )
    if action == "watchStatus":
        body = (
            "event: status\n"
            'data: {"status":"STATUS_WAIT_CODE","activationId":"act_999","code":""}\n\n'
            "event: status\n"
            'data: {"status":"STATUS_OK","activationId":"act_999",'
            '"code":"482910","sender":"Zepto"}\n\n'
            'event: done\ndata: {"reason":"terminal"}\n\n'
        )
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, text=body)
    if action == "getStatus":
        if params.get("id") == "bad":
            return httpx.Response(403, text="BAD_KEY")
        return httpx.Response(
            200,
            json={
                "status": "STATUS_OK",
                "activationId": "act_999",
                "code": "482910",
                "phoneNumber": "919876543210",
                "fullSms": "Your OTP is 482910",
                "sender": "Zepto",
                "sms": [{"code": "482910", "text": "Your OTP is 482910", "sender": "Zepto"}],
            },
        )
    if action == "setStatus":
        st = params.get("status")
        msg = "ACCESS_CANCEL" if st in {"8", "-1"} else "ACCESS_ACTIVATION"
        return httpx.Response(
            200,
            json={"status": "success", "message": msg, "activationId": params.get("id")},
        )
    if action == "getNumbersStatus":
        return httpx.Response(
            200,
            json={
                "act_999": {
                    "phone": "+919876543210",
                    "countryId": 22,
                    "countryName": "India",
                    "serviceName": "Zepto",
                    "status": "received",
                    "sms": [{"code": "482910", "content": "Your OTP is 482910", "sender": "Zepto"}],
                }
            },
        )
    return httpx.Response(400, text=json.dumps({"status": "error", "code": "BAD_SERVICE"}))


def test_sync_client_full_lifecycle_and_icons(tmp_path: Path) -> None:
    http = httpx.Client(transport=httpx.MockTransport(_mock_handler))
    with NexNumClient(api_key="nxn_test_key", http_client=http) as client:
        assert client.get_balance().balance == 150.25
        quotes = client.get_quotes(country="India", service="Zepto")
        assert len(quotes) == 1
        assert quotes[0].provider_name == "NexSms"
        assert quotes[0].country_flag_url == "https://nexnum.in/assets/icons/flags/in.svg"

        with client.activate(service=777, country=22, operator="4591") as act:
            assert act.e164 == "+919876543210"
            otp = act.wait_for_otp(timeout=10, use_sse=True)
            assert otp.code == "482910"
            done = act.complete()
            assert done.message == "ACCESS_ACTIVATION"

        orders = client.get_active_orders()
        assert orders["act_999"].latest_code == "482910"

        with pytest.raises(NoNumbersError):
            client.get_number(0, 22)
        with pytest.raises(InvalidKeyError):
            client.get_status("bad")

        saved = client.download_icons(tmp_path, limit=2)
        assert len(saved) == 2
        assert all(p.exists() for p in saved)


def test_download_icons_skips_html_soft_404(tmp_path: Path) -> None:
    def _handler(request: httpx.Request) -> httpx.Response:
        if request.url.params.get("action") == "getCountriesList":
            return httpx.Response(
                200,
                json={
                    "countries": [
                        {
                            "id": 1,
                            "name": "BadFlag",
                            "code": "bf",
                            "flagIcon": "/assets/icons/flags/html-fallback.svg",
                        }
                    ]
                },
            )
        if request.url.params.get("action") == "getServicesList":
            return httpx.Response(200, json={"services": []})
        return _mock_handler(request)

    http = httpx.Client(transport=httpx.MockTransport(_handler))
    with NexNumClient(api_key="nxn_test_key", http_client=http) as client:
        saved = client.download_icons(tmp_path)
    assert saved == []
    assert list(tmp_path.rglob("*.svg")) == []


def test_activation_auto_cancels_on_unhandled_error() -> None:
    calls: list[str] = []

    def _tracking(request: httpx.Request) -> httpx.Response:
        calls.append(f"{request.url.params.get('action')}:{request.url.params.get('status', '')}")
        return _mock_handler(request)

    http = httpx.Client(transport=httpx.MockTransport(_tracking))
    with (
        NexNumClient(api_key="nxn_test_key", http_client=http) as client,
        pytest.raises(RuntimeError),
        client.activate(service=777, country=22),
    ):
        raise RuntimeError("boom")
    assert "setStatus:8" in calls


@pytest.mark.asyncio
async def test_async_client_full_lifecycle() -> None:
    http = httpx.AsyncClient(transport=httpx.MockTransport(_mock_handler))
    async with AsyncNexNumClient(api_key="nxn_test_key", http_client=http) as client:
        bal = await client.get_balance()
        assert bal.display == "150.25"
        quotes = await client.get_quotes(country="India", service="Zepto")
        assert quotes[0].provider_id == "4591"

        async with await client.activate(service=777, country=22, operator="4591") as act:
            otp = await act.wait_for_otp(timeout=10, use_sse=True)
            assert otp.code == "482910"
            assert (await act.complete()).message == "ACCESS_ACTIVATION"
