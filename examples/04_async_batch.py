"""Concurrent quotes and balance lookup with AsyncNexNumClient."""

from __future__ import annotations

import asyncio

from nexnum import AsyncNexNumClient


async def main() -> None:
    async with AsyncNexNumClient() as client:
        balance, india_quotes, usa_quotes = await asyncio.gather(
            client.get_balance(),
            client.get_quotes(country="India", service="Telegram", sort_by="most_stock"),
            client.get_quotes(country="United States", service="Telegram", sort_by="lowest_price"),
        )
        print(f"Balance: {balance.display} {balance.currency}")
        print(f"India quotes: {len(india_quotes)} | USA quotes: {len(usa_quotes)}")


if __name__ == "__main__":
    asyncio.run(main())
