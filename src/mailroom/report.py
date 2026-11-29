import csv
import json
from collections import Counter
from pathlib import Path


def build_report(subscribers: Path, outbox: Path) -> list[str]:
    with subscribers.open(encoding="utf-8", newline="") as file:
        group_of = {row["email"]: row["group"] for row in csv.DictReader(file)}
    sent = json.loads((outbox / "sent.json").read_text(encoding="utf-8"))
    counts: Counter[str] = Counter()
    failures: list[str] = []
    for entry in sent:
        if int(entry["status"]) < 300:
            counts[group_of.get(entry["to"], "unknown")] += 1
        else:
            failures.append(f"{entry['to']}: status {entry['status']}")
    lines = [f"{group}: {counts[group]}" for group in sorted(counts)]
    lines.append(f"Failures: {len(failures)}")
    lines.extend(failures)
    return lines
