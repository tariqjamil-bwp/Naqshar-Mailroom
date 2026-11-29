import csv
from collections import Counter
from pathlib import Path

DEFAULT_SUBSCRIBERS_CSV = Path("data/subscribers.csv")


def count_by_group(path: Path) -> tuple[int, Counter[str]]:
    with path.open(encoding="utf-8", newline="") as file:
        groups = Counter(row["group"] for row in csv.DictReader(file))
    return sum(groups.values()), groups
