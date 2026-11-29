from pathlib import Path

import pytest

from mailroom.commands import main

HEADER = "first_name,last_name,email,group,joined_on,consent\n"


def test_six_problems_and_two_good_rows_exit_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "signups.csv"
    rows = [
        "Maria,Lopez,maria.lopez@example.com,tea-curious,2026-11-02,waitlist form",
        "Omar,Farooq,,gift-buyers,2026-11-03,waitlist form",
        "Lena,Weber,lena.weber@example.com,daily-drinkers,2026-11-04,",
        "Kofi,Mensah,kofi.mensah@example.com,Gift Buyers,2026-11-05,waitlist form",
        "Hana,Sato,hana.sato@example.com,tea-curious,21/10/2026,waitlist form",
        "Sara,Ali,sara.example@gmail.com,gift-buyers,2026-11-06,waitlist form",
        "Tom,Lee,tom.lee@example.com,daily-drinkers,2027-01-15,waitlist form",
        "Ines,Costa,ines.costa@example.com,daily-drinkers,2026-11-07,waitlist form",
    ]
    path.write_text(HEADER + "\n".join(rows) + "\n", encoding="utf-8")

    assert main(["import", str(path), "--run-date", "2026-11-20"]) == 1
    out = capsys.readouterr().out.splitlines()
    assert sum(line.startswith("accepted") for line in out) == 2
    assert sum(line.startswith("rejected") for line in out) == 6


def test_missing_file_is_one_sentence_and_exit_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["import", str(tmp_path / "nope.csv")]) == 2
    captured = capsys.readouterr()
    assert "Traceback" not in captured.err
    assert "nope.csv" in captured.err


def test_wrong_columns_is_one_sentence_and_exit_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "wrong.csv"
    path.write_text("name,mail\nMaria,maria@example.com\n", encoding="utf-8")
    assert main(["import", str(path)]) == 2
    captured = capsys.readouterr()
    assert "Traceback" not in captured.err
    assert "columns" in captured.err
