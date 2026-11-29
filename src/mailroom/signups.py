import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError

REQUIRED_COLUMNS = ("first_name", "last_name", "email", "group", "joined_on", "consent")


class InputError(Exception):
    """A file we cannot read at all; the message is one plain sentence."""


Group = Literal["tea-curious", "gift-buyers", "daily-drinkers"]


class Signup(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    group: Group
    joined_on: date
    consent: Annotated[str, Field(min_length=1)]


@dataclass
class Result:
    first_name: str
    last_name: str
    accepted: bool
    reason: str = ""


def check_shape(path: Path) -> list[Result]:
    results: list[Result] = []
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise InputError(
                f"The file is missing these columns: {', '.join(missing)}."
            )
        for row in reader:
            name = (row.get("first_name", ""), row.get("last_name", ""))
            try:
                Signup.model_validate(row)
            except ValidationError as error:
                first_error = error.errors()[0]
                field = ".".join(str(part) for part in first_error["loc"])
                results.append(Result(*name, False, f"{field}: {first_error['msg']}"))
            else:
                results.append(Result(*name, True))
    return results


PRACTICE_DOMAINS = ("example.com", "resend.dev")


def check_signups(path: Path, run_date: date) -> list[Result]:
    """Shape rules from the model, then our own rules for what the data means."""
    results: list[Result] = []
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    for row, shape in zip(rows, check_shape(path), strict=True):
        if not shape.accepted:
            results.append(shape)
            continue
        email = row["email"]
        joined_on = date.fromisoformat(row["joined_on"])
        if email.rsplit("@", 1)[-1] not in PRACTICE_DOMAINS:
            reason = "email: only example.com or resend.dev may get practice mail"
            results.append(Result(shape.first_name, shape.last_name, False, reason))
        elif joined_on > run_date:
            reason = "joined_on: joined after the run date"
            results.append(Result(shape.first_name, shape.last_name, False, reason))
        else:
            results.append(shape)
    return results
