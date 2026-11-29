import json
from datetime import date
from pathlib import Path

from mailroom.issue import Issue
from mailroom.subscribers import Subscriber

COMPANY_ADDRESS = "12 Leaf Lane, Portland, OR 97201"
UNSUBSCRIBE_URL = "https://kettlebird.example/unsubscribe"


def build_plan(
    issue: Issue, subscribers: list[Subscriber], run_date: date
) -> dict[str, object]:
    entries = []
    for subscriber in subscribers:
        text = issue.personalize(subscriber.first_name)
        text = text.replace("{{company_address}}", COMPANY_ADDRESS)
        text = text.replace("{{unsubscribe_url}}", UNSUBSCRIBE_URL)
        entries.append({"to": subscriber.email, "subject": issue.subject, "text": text})
    return {"run_date": run_date.isoformat(), "entries": entries}


def write_plan(plan: dict[str, object], outbox: Path) -> Path:
    outbox.mkdir(parents=True, exist_ok=True)
    path = outbox / "plan.json"
    path.write_text(
        json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return path
