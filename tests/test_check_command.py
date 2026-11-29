from pathlib import Path

import pytest

from mailroom.subscribers import main

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def run_from_project_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(PROJECT_ROOT)


def test_check_prints_ok_and_exits_0_for_issue_01(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["check", "issues/issue-01.md"]) == 0
    assert capsys.readouterr().out.strip() == "OK"


def test_check_prints_each_problem_and_exits_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    broken = tmp_path / "broken.md"
    broken.write_text(
        (PROJECT_ROOT / "issues" / "issue-01.md")
        .read_text(encoding="utf-8")
        .replace("{{first_name}}", "friend"),
        encoding="utf-8",
    )
    assert main(["check", str(broken)]) == 1
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 1
    assert "first_name" in out[0]
