import argparse
import asyncio
import json
import sys
import time
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from mailroom.checks import check_issue
from mailroom.issue import Issue
from mailroom.join_window import joined_in_window
from mailroom.plan import build_plan, write_plan
from mailroom.report import build_report
from mailroom.schedule import next_send
from mailroom.sender import (
    RefusedError,
    SendError,
    api_key,
    api_url,
    get_email,
    idempotency_key,
    make_client,
    require_practice_recipient,
    send_one,
)
from mailroom.sending import send_plan
from mailroom.signups import InputError, check_signups
from mailroom.subscribers import (
    DEFAULT_SUBSCRIBERS_CSV,
    count_by_group,
    read_subscribers,
)


def main(argv: list[str] | None = None, today: date | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mailroom")
    commands = parser.add_subparsers(dest="command", required=True)

    subscribers = commands.add_parser("subscribers", help="count subscribers")
    subscribers.add_argument(
        "path", nargs="?", type=Path, default=DEFAULT_SUBSCRIBERS_CSV
    )
    subscribers.add_argument("--since-days", type=int)
    subscribers.add_argument("--run-date", type=date.fromisoformat)

    imports = commands.add_parser("import", help="check a sign-up file")
    imports.add_argument("path", type=Path)
    imports.add_argument("--run-date", type=date.fromisoformat)

    commands.add_parser("guard", help="check a Claude Code hook tool call on stdin")

    report_cmd = commands.add_parser("report", help="report what was sent")
    report_cmd.add_argument("--subscribers", type=Path, default=DEFAULT_SUBSCRIBERS_CSV)
    report_cmd.add_argument("--outbox", type=Path, default=Path("outbox"))

    send_cmd = commands.add_parser("send", help="send an issue, or dry-run it")
    send_cmd.add_argument("issue", type=Path)
    send_cmd.add_argument("--dry-run", action="store_true")
    send_cmd.add_argument("--run-date", type=date.fromisoformat)
    send_cmd.add_argument("--subscribers", type=Path, default=DEFAULT_SUBSCRIBERS_CSV)
    send_cmd.add_argument("--outbox", type=Path, default=Path("outbox"))
    send_cmd.add_argument("--latency", type=float, default=0.0)
    send_cmd.add_argument("--at-once", type=int, default=1)

    one = commands.add_parser(
        "send-one", help="send one test email to the practice server"
    )
    one.add_argument("issue", type=Path)
    one.add_argument("--to", required=True)

    check = commands.add_parser("check", help="check one issue file")
    check.add_argument("path", type=Path)

    send = commands.add_parser("next-send", help="show the next send date")
    send.add_argument("--run-date", type=date.fromisoformat)

    args = parser.parse_args(argv)
    try:
        return run(args, today)
    except FileNotFoundError as error:
        print(f"Cannot find the file: {error.filename}", file=sys.stderr)
        return 2
    except InputError as error:
        print(str(error), file=sys.stderr)
        return 2
    except (RefusedError, SendError) as error:
        print(str(error), file=sys.stderr)
        return 2


GUARDED_TOOLS = ("send-email", "send-batch-emails")


def guard(payload_text: str) -> int:
    payload = json.loads(payload_text)
    if payload.get("tool_name") not in GUARDED_TOOLS:
        return 0
    tool_input = payload.get("tool_input", {})
    messages = [tool_input] + list(tool_input.get("emails", []))
    addresses = [
        address
        for message in messages
        for field in ("to", "cc", "bcc")
        for address in message.get(field, [])
    ]
    for address in addresses:
        try:
            require_practice_recipient(address)
        except RefusedError as error:
            print(str(error), file=sys.stderr)
            return 2
    return 0


def send_entries(
    plan: dict[str, object], latency: float, at_once: int, issue_id: str
) -> int:
    entries = plan["entries"]
    assert isinstance(entries, list)
    started = time.perf_counter()

    async def go() -> list[httpx.Response]:
        async with httpx.AsyncClient(
            base_url=api_url(),
            headers={"Authorization": f"Bearer {api_key()}"},
            timeout=10,
        ) as client:
            return await send_plan(client, entries, latency, at_once, issue_id)

    responses = asyncio.run(go())
    record = [
        {"id": r.json().get("id"), "to": e["to"], "status": r.status_code}
        for e, r in zip(entries, responses, strict=True)
    ]
    outbox = Path("outbox")
    outbox.mkdir(exist_ok=True)
    (outbox / "sent.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    sent = sum(r.status_code < 300 for r in responses)
    print(
        f"Sent {sent} of {len(responses)} in {time.perf_counter() - started:.1f} seconds"
    )
    return 0 if sent == len(responses) else 1


def run(args: argparse.Namespace, today: date | None) -> int:
    if args.command == "import":
        run_date = args.run_date or today or datetime.now(UTC).astimezone().date()
        results = check_signups(args.path, run_date)
        for result in results:
            name = f"{result.first_name} {result.last_name}"
            if result.accepted:
                print(f"accepted {name}")
            else:
                print(f"rejected {name}: {result.reason}")
        return 1 if any(not result.accepted for result in results) else 0

    if args.command == "guard":
        return guard(sys.stdin.read())

    if args.command == "report":
        for line in build_report(args.subscribers, args.outbox):
            print(line)
        return 0

    if args.command == "send-one":
        issue = Issue.from_file(args.issue)
        with make_client(api_url(), api_key()) as client:
            response = send_one(
                client,
                args.to,
                issue.subject,
                issue.personalize("Tester"),
                idempotency_key(args.issue.stem, args.to),
            )
            print(response.status_code)
            print(response.json().get("id"))
            fetched = get_email(client, response.json()["id"])
            print(f"status {fetched.status_code}: {fetched.json().get('last_event')}")
        return 0

    if args.command == "send":
        problems = check_issue(args.issue.read_text(encoding="utf-8"))
        if problems:
            for problem in problems:
                print(problem)
            return 1
        run_date = args.run_date or today or datetime.now(UTC).astimezone().date()
        plan = build_plan(
            Issue.from_file(args.issue), read_subscribers(args.subscribers), run_date
        )
        path = write_plan(plan, args.outbox)
        if not args.dry_run:
            return send_entries(plan, args.latency, args.at_once, args.issue.stem)
        entries = plan["entries"]
        assert isinstance(entries, list)
        print(f"Wrote {len(entries)} entries to {path}")
        return 0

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
