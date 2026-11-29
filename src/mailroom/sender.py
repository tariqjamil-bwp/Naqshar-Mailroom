import os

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


def send_one(client: httpx.Client, to: str, subject: str, text: str) -> httpx.Response:
    require_localhost(str(client.base_url))
    require_practice_recipient(to)
    try:
        response = client.post(
            "/emails",
            json={"from": FROM_ADDRESS, "to": [to], "subject": subject, "text": text},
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
