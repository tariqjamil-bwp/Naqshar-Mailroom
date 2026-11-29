from pathlib import Path

import pytest

from mailroom.commands import main

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SUBSCRIBERS_CSV = PROJECT_ROOT / "data" / "subscribers.csv"


def test_practice_file_has_24_subscribers_in_total(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["subscribers", str(SUBSCRIBERS_CSV)]) == 0

    assert "Total: 24" in capsys.readouterr().out


def test_practice_file_has_8_subscribers_in_each_group(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["subscribers", str(SUBSCRIBERS_CSV)]) == 0

    out = capsys.readouterr().out
    assert "tea-curious: 8" in out
    assert "gift-buyers: 8" in out
    assert "daily-drinkers: 8" in out


def test_six_row_copy_prints_six(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    copy = tmp_path / "six.csv"
    header, *rows = SUBSCRIBERS_CSV.read_text(encoding="utf-8").splitlines()
    copy.write_text("\n".join([header, *rows[:6]]) + "\n", encoding="utf-8")

    assert main(["subscribers", str(copy)]) == 0

    assert "Total: 6" in capsys.readouterr().out
