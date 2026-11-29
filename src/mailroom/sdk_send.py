import resend

from mailroom.sender import FROM_ADDRESS, api_key, api_url


def send_with_sdk(to: str, subject: str, text: str, key: str) -> str:
    """The same send as sender.send_one, using the official resend package."""
    resend.api_key = api_key()
    resend.api_url = api_url()
    response = resend.Emails.send(
        {"from": FROM_ADDRESS, "to": [to], "subject": subject, "text": text},
        {"idempotency_key": key},
    )
    return str(response["id"])
