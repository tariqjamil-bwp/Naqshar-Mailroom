from datetime import date
from pathlib import Path

from mailroom.issue import Issue
from mailroom.subscribers import Subscriber, read_subscribers

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SUBSCRIBERS_CSV = PROJECT_ROOT / "data" / "subscribers.csv"
ISSUE_01 = PROJECT_ROOT / "issues" / "issue-01.md"


def test_issue_01_has_one_link() -> None:
    issue = Issue.from_file(ISSUE_01)
    assert issue.links == ["https://kettlebird.example/steep-club"]


def test_personalize_fills_the_first_name_and_keeps_unsubscribe_url() -> None:
    issue = Issue.from_file(ISSUE_01)
    text = issue.personalize("Ayesha")
    assert "Hi Ayesha," in text
    assert "{{unsubscribe_url}}" in text
    assert "{{first_name}}" not in text


def test_read_subscribers_returns_subscriber_objects() -> None:
    subscribers = read_subscribers(SUBSCRIBERS_CSV)
    assert len(subscribers) == 24
    first = subscribers[0]
    assert first == Subscriber(
        first_name="Ayesha",
        last_name="Khan",
        email="ayesha.khan@example.com",
        group="tea-curious",
        joined_on=date(2026, 9, 14),
        consent="waitlist form",
    )
