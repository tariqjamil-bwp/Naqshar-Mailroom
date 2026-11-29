import json

import httpx
import pytest

from mailroom.sender import RefusedError, SendError, get_email, make_client, send_one


def recording_client(calls: list[httpx.Request], status: int = 200) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(status, json={"id": "abc123"})

    return httpx.Client(
        base_url="http://localhost:4000",
        headers={"Authorization": "Bearer re_practice"},
        transport=httpx.MockTransport(handler),
    )


def test_refuses_a_gmail_recipient_before_any_request() -> None:
    calls: list[httpx.Request] = []
    client = recording_client(calls)
    with pytest.raises(RefusedError, match="example.com or resend.dev"):
        send_one(client, "sara.example@gmail.com", "Hi", "Text", "k")
    assert calls == []


def test_refuses_any_url_that_is_not_localhost() -> None:
    with pytest.raises(RefusedError, match="not the practice server"):
        make_client("https://api.resend.com", "re_practice")


def test_send_one_posts_json_with_the_bearer_key() -> None:
    calls: list[httpx.Request] = []
    client = recording_client(calls)
    response = send_one(client, "delivered@resend.dev", "Hi", "Hello", "k")
    assert response.status_code == 200
    assert response.json()["id"] == "abc123"
    request = calls[0]
    assert request.method == "POST"
    assert request.url.path == "/emails"
    assert request.headers["authorization"] == "Bearer re_practice"
    assert json.loads(request.content) == {
        "from": "onboarding@resend.dev",
        "to": ["delivered@resend.dev"],
        "subject": "Hi",
        "text": "Hello",
    }


def test_get_email_fetches_by_id() -> None:
    calls: list[httpx.Request] = []
    client = recording_client(calls)
    get_email(client, "abc123")
    assert calls[0].method == "GET"
    assert calls[0].url.path == "/emails/abc123"


def failing_client(
    calls: list[httpx.Request], status: int, message: str
) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(status, json={"statusCode": status, "message": message})

    return httpx.Client(
        base_url="http://localhost:4000",
        headers={"Authorization": "Bearer re_practice"},
        transport=httpx.MockTransport(handler),
    )


def test_422_shows_the_server_message_and_is_not_retried() -> None:
    calls: list[httpx.Request] = []
    client = failing_client(calls, 422, "Missing required field: subject")
    with pytest.raises(SendError, match="Missing required field: subject"):
        send_one(client, "delivered@resend.dev", "", "Text", "k")
    assert len(calls) == 1


def test_unknown_id_says_the_id_is_unknown_and_is_not_retried() -> None:
    calls: list[httpx.Request] = []
    client = failing_client(calls, 404, "Email not found")
    with pytest.raises(SendError, match="No email has that id"):
        get_email(client, "does-not-exist")
    assert len(calls) == 1


def test_no_connection_says_the_practice_server_is_not_running() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    client = httpx.Client(
        base_url="http://localhost:4000",
        headers={"Authorization": "Bearer re_practice"},
        transport=httpx.MockTransport(handler),
    )
    with pytest.raises(SendError, match="npx emulate@0.12.3 start --service resend"):
        send_one(client, "delivered@resend.dev", "Hi", "Text", "k")
