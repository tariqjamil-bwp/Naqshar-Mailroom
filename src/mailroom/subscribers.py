import csv
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DEFAULT_SUBSCRIBERS_CSV = Path("data/subscribers.csv")


@dataclass
class Subscriber:
    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: date
    consent: str


def read_subscribers(path: Path) -> list[Subscriber]:
    with path.open(encoding="utf-8", newline="") as file:
        return [
            Subscriber(
                first_name=row["first_name"],
                last_name=row["last_name"],
                email=row["email"],
                group=row["group"],
                joined_on=date.fromisoformat(row["joined_on"]),
                consent=row["consent"],
            )
            for row in csv.DictReader(file)
        ]


def count_by_group(path: Path) -> tuple[int, Counter[str]]:
    groups = Counter(subscriber.group for subscriber in read_subscribers(path))
    return sum(groups.values()), groups
