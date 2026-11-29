from datetime import date
from pathlib import Path

import pytest

from mailroom.subscribers import main

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def run_from_project_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(PROJECT_ROOT)


def test_since_days_without_run_date_uses_today(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["subscribers", "--since-days", "30"], today=date(2026, 11, 20)) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "Total: 7"


def test_next_send_without_run_date_uses_today(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["next-send"], today=date(2026, 11, 20)) == 0
    assert capsys.readouterr().out.strip() == "2026-12-07"
