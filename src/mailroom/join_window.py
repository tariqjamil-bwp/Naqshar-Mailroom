import csv
from datetime import date, timedelta
from pathlib import Path


def read_subscribers(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def joined_in_window(path: Path, run_date: date, days: int = 30) -> list[str]:
    earliest = run_date - timedelta(days=days)
    return [
        f"{row['first_name']} {row['last_name']}"
        for row in read_subscribers(path)
        if earliest <= date.fromisoformat(row["joined_on"]) <= run_date
    ]
