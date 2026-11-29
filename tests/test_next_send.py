from datetime import date

from mailroom.schedule import next_send


def test_run_date_20_november_2026_gives_7_december_2026() -> None:
    assert next_send(date(2026, 11, 20)) == date(2026, 12, 7)


def test_run_date_7_december_2026_gives_4_january_2027() -> None:
    assert next_send(date(2026, 12, 7)) == date(2027, 1, 4)
