import asyncio

import httpx

from mailroom.sender import (
    FROM_ADDRESS,
    RETRY_WAITS,
    idempotency_key,
    require_practice_recipient,
)


def _retryable(response: httpx.Response) -> bool:
    return response.status_code == 429 or response.status_code >= 500


async def send_plan(
    client: httpx.AsyncClient,
    entries: list[dict[str, str]],
    latency: float,
    at_once: int,
    issue_id: str = "issue",
) -> list[httpx.Response]:
    """Send every entry, waiting `latency` before each request, at most `at_once` in flight.

    Responses come back in the plan's order.
    """
    for entry in entries:
        require_practice_recipient(entry["to"])
    limit = asyncio.Semaphore(at_once)

    async def send_one(entry: dict[str, str]) -> httpx.Response:
        async with limit:
            body = {
                "from": FROM_ADDRESS,
                "to": [entry["to"]],
                "subject": entry["subject"],
                "text": entry["text"],
            }
            headers = {"Idempotency-Key": idempotency_key(issue_id, entry["to"])}
            for number in range(len(RETRY_WAITS) + 1):
                await asyncio.sleep(latency)
                try:
                    response = await client.post("/emails", json=body, headers=headers)
                except httpx.TransportError:
                    if number == len(RETRY_WAITS):
                        raise
                else:
                    if response.status_code < 400 or not _retryable(response):
                        return response
                    if number == len(RETRY_WAITS):
                        return response
                if number < len(RETRY_WAITS):
                    await asyncio.sleep(RETRY_WAITS[number])
            raise RuntimeError("unreachable")

    return list(await asyncio.gather(*(send_one(entry) for entry in entries)))
