from pathlib import Path

import pytest

from mailroom.commands import main

HEADER = "first_name,last_name,email,group,joined_on,consent\n"


@pytest.fixture
def signups(tmp_path: Path) -> Path:
    path = tmp_path / "signups.csv"
    rows = [
        "Maria,Lopez,maria.lopez@example.com,tea-curious,2026-11-02,waitlist form",
        "Sara,Ali,someone@example.org,gift-buyers,2026-11-06,waitlist form",
        "Tom,Lee,tom.lee@example.com,daily-drinkers,2027-01-15,waitlist form",
        "Ines,Costa,ines.costa@example.com,daily-drinkers,2026-11-07,waitlist form",
    ]
    path.write_text(HEADER + "\n".join(rows) + "\n", encoding="utf-8")
    return path


def test_only_maria_and_ines_are_accepted_for_run_date_20_november(
    signups: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["import", str(signups), "--run-date", "2026-11-20"]) == 1
    out = capsys.readouterr().out.splitlines()
    accepted = [line for line in out if line.startswith("accepted")]
    assert accepted == ["accepted Maria Lopez", "accepted Ines Costa"]


def test_address_outside_our_practice_domains_is_rejected(
    signups: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["import", str(signups), "--run-date", "2026-11-20"])
    out = capsys.readouterr().out
    assert "rejected Sara Ali" in out
    assert "example.com or resend.dev" in out


def test_join_date_after_run_date_is_rejected(
    signups: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["import", str(signups), "--run-date", "2026-11-20"])
    out = capsys.readouterr().out
    assert "rejected Tom Lee" in out
    assert "after the run date" in out
