import json

import httpx
import pytest

from mailroom.sender import RefusedError, get_email, make_client, send_one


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
        send_one(client, "sara.example@gmail.com", "Hi", "Text")
    assert calls == []


def test_refuses_any_url_that_is_not_localhost() -> None:
    with pytest.raises(RefusedError, match="not the practice server"):
        make_client("https://api.resend.com", "re_practice")


def test_send_one_posts_json_with_the_bearer_key() -> None:
    calls: list[httpx.Request] = []
    client = recording_client(calls)
    response = send_one(client, "delivered@resend.dev", "Hi", "Hello")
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
