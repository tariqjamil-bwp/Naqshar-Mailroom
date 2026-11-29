import argparse
import csv
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path

from mailroom.checks import check_issue
from mailroom.join_window import joined_in_window
from mailroom.schedule import next_send

DEFAULT_SUBSCRIBERS_CSV = Path("data/subscribers.csv")


def count_by_group(path: Path) -> tuple[int, Counter[str]]:
    with path.open(encoding="utf-8", newline="") as file:
        groups = Counter(row["group"] for row in csv.DictReader(file))
    return sum(groups.values()), groups


def main(argv: list[str] | None = None, today: date | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mailroom")
    commands = parser.add_subparsers(dest="command", required=True)

    subscribers = commands.add_parser("subscribers", help="count subscribers")
    subscribers.add_argument(
        "path", nargs="?", type=Path, default=DEFAULT_SUBSCRIBERS_CSV
    )
    subscribers.add_argument("--since-days", type=int)
    subscribers.add_argument("--run-date", type=date.fromisoformat)

    check = commands.add_parser("check", help="check one issue file")
    check.add_argument("path", type=Path)

    send = commands.add_parser("next-send", help="show the next send date")
    send.add_argument("--run-date", type=date.fromisoformat)

    args = parser.parse_args(argv)

    if args.command == "check":
        problems = check_issue(args.path.read_text(encoding="utf-8"))
        for problem in problems:
            print(problem)
        if problems:
            return 1
        print("OK")
        return 0

    # The command line is the only place that reads the clock.
    if args.run_date is None:
        args.run_date = today or datetime.now(UTC).astimezone().date()

    if args.command == "next-send":
        print(next_send(args.run_date).isoformat())
        return 0

    if args.since_days is not None:
        names = joined_in_window(args.path, args.run_date, args.since_days)
        for name in names:
            print(name)
        print(f"Total: {len(names)}")
        return 0

    total, groups = count_by_group(args.path)
    print(f"Total: {total}")
    for group in sorted(groups):
        print(f"{group}: {groups[group]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
