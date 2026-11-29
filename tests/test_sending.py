import asyncio
import json

import httpx
import pytest

from mailroom.sending import send_plan

ENTRIES = [
    {"to": f"person{i}@example.com", "subject": "Hi", "text": f"Message {i}"}
    for i in range(12)
]


def make_async_client(
    seen: list[str], in_flight: list[int], peak: list[int]
) -> httpx.AsyncClient:
    async def handler(request: httpx.Request) -> httpx.Response:
        in_flight[0] += 1
        peak[0] = max(peak[0], in_flight[0])
        await asyncio.sleep(0.01)
        body = json.loads(request.content)
        seen.append(body["text"])
        in_flight[0] -= 1
        return httpx.Response(200, json={"id": body["text"]})

    return httpx.AsyncClient(
        base_url="http://localhost:4000",
        transport=httpx.MockTransport(handler),
    )


@pytest.mark.asyncio
async def test_at_once_five_never_runs_more_than_five() -> None:
    seen: list[str] = []
    in_flight = [0]
    peak = [0]
    async with make_async_client(seen, in_flight, peak) as client:
        await send_plan(client, ENTRIES, latency=0.0, at_once=5)
    assert peak[0] <= 5
    assert peak[0] > 1


@pytest.mark.asyncio
async def test_results_come_back_in_plan_order() -> None:
    seen: list[str] = []
    in_flight = [0]
    peak = [0]
    async with make_async_client(seen, in_flight, peak) as client:
        responses = await send_plan(client, ENTRIES, latency=0.0, at_once=5)
    ids = [r.json()["id"] for r in responses]
    assert ids == [entry["text"] for entry in ENTRIES]
