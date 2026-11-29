import csv
import json
from pathlib import Path

import pytest

from mailroom.commands import main

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SUBSCRIBERS = PROJECT_ROOT / "data" / "subscribers.csv"


def test_after_a_send_to_all_24_the_report_says_8_per_group_and_no_failures(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with SUBSCRIBERS.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    sent = [
        {"id": f"id-{i}", "to": row["email"], "status": 200}
        for i, row in enumerate(rows)
    ]
    (tmp_path / "sent.json").write_text(json.dumps(sent), encoding="utf-8")

    assert (
        main(["report", "--subscribers", str(SUBSCRIBERS), "--outbox", str(tmp_path)])
        == 0
    )
    out = capsys.readouterr().out
    assert "tea-curious: 8" in out
    assert "gift-buyers: 8" in out
    assert "daily-drinkers: 8" in out
    assert "Failures: 0" in out
