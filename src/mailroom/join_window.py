from datetime import date, timedelta
from pathlib import Path

from mailroom.subscribers import read_subscribers


def joined_in_window(path: Path, run_date: date, days: int = 30) -> list[str]:
    earliest = run_date - timedelta(days=days)
    return [
        f"{subscriber.first_name} {subscriber.last_name}"
        for subscriber in read_subscribers(path)
        if earliest <= subscriber.joined_on <= run_date
    ]
