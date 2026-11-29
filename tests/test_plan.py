import json
from pathlib import Path

from mailroom.commands import main

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ISSUE = PROJECT_ROOT / "issues" / "issue-01.md"
SUBSCRIBERS = PROJECT_ROOT / "data" / "subscribers.csv"


def test_dry_run_writes_one_entry_per_subscriber(tmp_path: Path) -> None:
    code = main(
        [
            "send",
            str(ISSUE),
            "--dry-run",
            "--run-date",
            "2026-12-07",
            "--subscribers",
            str(SUBSCRIBERS),
            "--outbox",
            str(tmp_path),
        ]
    )
    assert code == 0
    plan = json.loads((tmp_path / "plan.json").read_text(encoding="utf-8"))
    assert plan["run_date"] == "2026-12-07"
    entries = plan["entries"]
    assert len(entries) == 24
    assert entries[0]["to"] == "ayesha.khan@example.com"
    assert "Hi Ayesha," in entries[0]["text"]
    assert "{{" not in entries[0]["text"]
    assert "12 Leaf Lane, Portland, OR 97201" in entries[0]["text"]
    assert "https://kettlebird.example/unsubscribe" in entries[0]["text"]


def test_issue_that_fails_the_check_writes_no_plan(tmp_path: Path) -> None:
    broken = tmp_path / "broken.md"
    broken.write_text("Preview: Hi.\n\nHi {{first_name}},\n", encoding="utf-8")
    code = main(
        [
            "send",
            str(broken),
            "--dry-run",
            "--run-date",
            "2026-12-07",
            "--subscribers",
            str(SUBSCRIBERS),
            "--outbox",
            str(tmp_path / "out"),
        ]
    )
    assert code == 1
    assert not (tmp_path / "out" / "plan.json").exists()
