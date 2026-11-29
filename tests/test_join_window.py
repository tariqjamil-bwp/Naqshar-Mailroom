from datetime import date
from pathlib import Path

from mailroom.join_window import joined_in_window

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SUBSCRIBERS_CSV = PROJECT_ROOT / "data" / "subscribers.csv"
HEADER = "first_name,last_name,email,group,joined_on,consent\n"


def write_one_subscriber(tmp_path: Path, joined_on: str) -> Path:
    path = tmp_path / "subscribers.csv"
    row = f"Ann,Lee,ann@example.com,tea-curious,{joined_on},waitlist form\n"
    path.write_text(HEADER + row, encoding="utf-8")
    return path


def test_run_date_2026_11_20_gives_7_new_subscribers() -> None:
    names = joined_in_window(SUBSCRIBERS_CSV, date(2026, 11, 20))

    assert len(names) == 7
    assert sorted(names) == sorted(
        [
            "Amara Diallo",
            "Noah Fischer",
            "Zainab Hussain",
            "Mateo Rossi",
            "Elif Demir",
            "Yusuf Celik",
            "Kwame Asante",
        ]
    )


def test_join_on_21_october_is_included_for_run_date_20_november(
    tmp_path: Path,
) -> None:
    path = write_one_subscriber(tmp_path, "2026-10-21")

    assert joined_in_window(path, date(2026, 11, 20)) == ["Ann Lee"]


def test_join_on_20_october_is_excluded_for_run_date_20_november(
    tmp_path: Path,
) -> None:
    path = write_one_subscriber(tmp_path, "2026-10-20")

    assert joined_in_window(path, date(2026, 11, 20)) == []


def test_join_on_run_date_is_included(tmp_path: Path) -> None:
    path = write_one_subscriber(tmp_path, "2026-11-20")

    assert joined_in_window(path, date(2026, 11, 20)) == ["Ann Lee"]


def test_run_date_with_no_joins_gives_none() -> None:
    assert joined_in_window(SUBSCRIBERS_CSV, date(2026, 1, 1)) == []


def test_run_date_passed_as_a_date_counts_the_same_window() -> None:
    assert len(joined_in_window(SUBSCRIBERS_CSV, date(2026, 11, 20))) == 7
