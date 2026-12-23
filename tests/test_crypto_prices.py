"""Crypto account symbols map to CoinGecko ids for the balance view."""
from __future__ import annotations

import asyncio

from bot.services import crypto_prices


class _FakeResponse:
    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self._data


class _FakeClient:
    calls: list = []

    def __init__(self, *args, **kwargs):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def get(self, url, params=None):
        _FakeClient.calls.append(params)
        ids = params["ids"].split(",")
        return _FakeResponse({cg: {"usd": float(i + 1)} for i, cg in enumerate(ids)})


def test_xno_maps_to_coingecko_nano():
    assert crypto_prices.SYMBOL_TO_CGID["XNO"] == "nano"


def test_fetch_prices_usd_requests_and_returns_xno(monkeypatch):
    _FakeClient.calls = []
    monkeypatch.setattr(crypto_prices.httpx, "AsyncClient", _FakeClient)
    out = asyncio.run(crypto_prices.fetch_prices_usd(["BTC", "XNO"]))
    assert _FakeClient.calls[0]["ids"] == "bitcoin,nano"
    assert out == {"BTC": 1.0, "XNO": 2.0}


def test_unknown_symbol_skips_request(monkeypatch):
    _FakeClient.calls = []
    monkeypatch.setattr(crypto_prices.httpx, "AsyncClient", _FakeClient)
    assert asyncio.run(crypto_prices.fetch_prices_usd(["NOPE"])) == {}
    assert _FakeClient.calls == []
