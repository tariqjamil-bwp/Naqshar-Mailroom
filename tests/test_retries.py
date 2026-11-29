import httpx
import pytest

from mailroom.sender import SendError, idempotency_key, send_with_retry


def scripted_client(statuses: list[int], calls: list[httpx.Request]) -> httpx.Client:
    queue = list(statuses)

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        status = queue.pop(0)
        return httpx.Response(status, json={"statusCode": status, "message": "x"})

    return httpx.Client(
        base_url="http://localhost:4000",
        headers={"Authorization": "Bearer re_practice"},
        transport=httpx.MockTransport(handler),
    )


def no_wait(_seconds: float) -> None:
    return None


def test_retries_a_503_and_then_succeeds() -> None:
    calls: list[httpx.Request] = []
    client = scripted_client([503, 503, 200], calls)
    response = send_with_retry(
        lambda: client.post("/emails", json={"to": ["a@example.com"]}), sleep=no_wait
    )
    assert response.status_code == 200
    assert len(calls) == 3


def test_never_retries_a_4xx() -> None:
    calls: list[httpx.Request] = []
    client = scripted_client([422], calls)
    with pytest.raises(SendError, match="422"):
        send_with_retry(
            lambda: client.post("/emails", json={"to": ["a@example.com"]}),
            sleep=no_wait,
        )
    assert len(calls) == 1


def test_gives_up_after_three_tries() -> None:
    calls: list[httpx.Request] = []
    client = scripted_client([500, 500, 500], calls)
    with pytest.raises(SendError):
        send_with_retry(
            lambda: client.post("/emails", json={"to": ["a@example.com"]}),
            sleep=no_wait,
        )
    assert len(calls) == 3


def test_idempotency_key_is_made_from_the_issue_and_the_recipient() -> None:
    assert (
        idempotency_key("issue-01", "delivered@resend.dev")
        == "issue-01/delivered@resend.dev"
    )
