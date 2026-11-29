import asyncio

import httpx

from mailroom.sender import FROM_ADDRESS, require_practice_recipient


async def send_plan(
    client: httpx.AsyncClient,
    entries: list[dict[str, str]],
    latency: float,
    at_once: int,
) -> list[httpx.Response]:
    """Send every entry, waiting `latency` before each request, at most `at_once` in flight.

    Responses come back in the plan's order.
    """
    for entry in entries:
        require_practice_recipient(entry["to"])
    limit = asyncio.Semaphore(at_once)

    async def send_one(entry: dict[str, str]) -> httpx.Response:
        async with limit:
            await asyncio.sleep(latency)
            return await client.post(
                "/emails",
                json={
                    "from": FROM_ADDRESS,
                    "to": [entry["to"]],
                    "subject": entry["subject"],
                    "text": entry["text"],
                },
            )

    return list(await asyncio.gather(*(send_one(entry) for entry in entries)))
