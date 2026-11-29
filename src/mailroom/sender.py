import os
import time
from collections.abc import Callable

import httpx

PRACTICE_HOSTS = ("localhost", "127.0.0.1")
PRACTICE_DOMAINS = ("example.com", "resend.dev")
FROM_ADDRESS = "onboarding@resend.dev"


class SendError(Exception):
    """A request the practice server did not accept, or could not be reached for."""


NOT_RUNNING = (
    "The practice server is not running. Start it in a second terminal with: "
    "npx emulate@0.12.3 start --service resend"
)


class RefusedError(Exception):
    """Raised before any request is sent, when a guard says no."""


def api_url() -> str:
    return os.environ.get("RESEND_API_URL", "http://localhost:4000")


def api_key() -> str:
    return os.environ.get("RESEND_API_KEY", "re_practice")


def require_localhost(url: str) -> None:
    host = httpx.URL(url).host
    if host not in PRACTICE_HOSTS:
        raise RefusedError(
            f"Refusing to send: {host} is not the practice server on localhost."
        )


def require_practice_recipient(email: str) -> None:
    domain = email.rsplit("@", 1)[-1]
    if domain not in PRACTICE_DOMAINS:
        raise RefusedError(
            f"Refusing to send to {email}: practice mail goes only to example.com or resend.dev."
        )


def make_client(base_url: str, key: str) -> httpx.Client:
    require_localhost(base_url)
    return httpx.Client(
        base_url=base_url, headers={"Authorization": f"Bearer {key}"}, timeout=10
    )


def server_message(response: httpx.Response) -> str:
    try:
        return str(response.json().get("message", response.text))
    except ValueError:
        return response.text


def send_one(
    client: httpx.Client, to: str, subject: str, text: str, key: str
) -> httpx.Response:
    require_localhost(str(client.base_url))
    require_practice_recipient(to)
    try:
        response = client.post(
            "/emails",
            json={"from": FROM_ADDRESS, "to": [to], "subject": subject, "text": text},
            headers={"Idempotency-Key": key},
        )
    except httpx.ConnectError:
        raise SendError(NOT_RUNNING) from None
    if response.status_code >= 400:
        raise SendError(
            f"The server refused the email ({response.status_code}): {server_message(response)}"
        )
    return response


def get_email(client: httpx.Client, email_id: str) -> httpx.Response:
    try:
        response = client.get(f"/emails/{email_id}")
    except httpx.ConnectError:
        raise SendError(NOT_RUNNING) from None
    if response.status_code == 404:
        raise SendError(f"No email has that id on the practice server: {email_id}")
    if response.status_code >= 400:
        raise SendError(
            f"The server could not return the email ({response.status_code})."
        )
    return response


def idempotency_key(issue_id: str, recipient: str) -> str:
    return f"{issue_id}/{recipient}"


RETRY_WAITS = (0.5, 1.0)


def _retryable(response: httpx.Response) -> bool:
    return response.status_code == 429 or response.status_code >= 500


def send_with_retry(
    attempt: Callable[[], httpx.Response],
    sleep: Callable[[float], None] = time.sleep,
) -> httpx.Response:
    """Try up to three times, only for no connection, a timeout, a 429 or a 5xx."""
    for number in range(len(RETRY_WAITS) + 1):
        try:
            response = attempt()
        except httpx.TransportError:
            if number == len(RETRY_WAITS):
                raise SendError(NOT_RUNNING) from None
        else:
            if response.status_code < 400:
                return response
            if not _retryable(response) or number == len(RETRY_WAITS):
                raise SendError(
                    f"The server refused the email ({response.status_code}): "
                    f"{server_message(response)}"
                )
        sleep(RETRY_WAITS[number])
    raise SendError("The email could not be sent.")
