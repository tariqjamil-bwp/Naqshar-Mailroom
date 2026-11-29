import argparse
import csv
from collections import Counter
from pathlib import Path

DEFAULT_SUBSCRIBERS_CSV = Path("data/subscribers.csv")


def count_by_group(path: Path) -> tuple[int, Counter[str]]:
    with path.open(encoding="utf-8", newline="") as file:
        groups = Counter(row["group"] for row in csv.DictReader(file))
    return sum(groups.values()), groups


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mailroom")
    commands = parser.add_subparsers(dest="command", required=True)
    subscribers = commands.add_parser("subscribers", help="count subscribers")
    subscribers.add_argument("path", nargs="?", type=Path, default=DEFAULT_SUBSCRIBERS_CSV)
    args = parser.parse_args(argv)

    total, groups = count_by_group(args.path)
    print(f"Total: {total}")
    for group in sorted(groups):
        print(f"{group}: {groups[group]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
