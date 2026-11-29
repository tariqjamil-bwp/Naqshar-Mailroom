from pathlib import Path

import pytest

from mailroom.commands import main
from mailroom.signups import check_shape

HEADER = "first_name,last_name,email,group,joined_on,consent\n"


@pytest.fixture
def signups(tmp_path: Path) -> Path:
    path = tmp_path / "signups.csv"
    rows = [
        "Maria,Lopez,maria.lopez@example.com,tea-curious,2026-11-02,waitlist form",
        "Omar,Farooq,,gift-buyers,2026-11-03,waitlist form",
        "Lena,Weber,lena.weber@example.com,daily-drinkers,2026-11-04,",
        "Kofi,Mensah,kofi.mensah@example.com,Gift Buyers,2026-11-05,waitlist form",
        "Hana,Sato,hana.sato@example.com,tea-curious,21/10/2026,waitlist form",
        "Sara,Ali,someone@example.org,gift-buyers,2026-11-06,waitlist form",
        "Tom,Lee,tom.lee@example.com,daily-drinkers,2027-01-15,waitlist form",
        "Ines,Costa,ines.costa@example.com,daily-drinkers,2026-11-07,waitlist form",
    ]
    path.write_text(HEADER + "\n".join(rows) + "\n", encoding="utf-8")
    return path


def test_import_accepts_the_shape_ok_rows(
    signups: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["import", str(signups)])
    out = capsys.readouterr().out.splitlines()
    accepted = [line for line in out if line.startswith("accepted")]
    assert [line.split()[1] for line in accepted] == ["Maria", "Sara", "Tom", "Ines"]


def test_import_rejects_bad_shape_with_a_reason(
    signups: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["import", str(signups)])
    out = capsys.readouterr().out
    assert "rejected Omar" in out and "email" in out
    assert "rejected Lena" in out and "consent" in out
    assert "rejected Kofi" in out and "group" in out
    assert "rejected Hana" in out and "joined_on" in out
