import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError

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


def check_signups(path: Path) -> list[Result]:
    results: list[Result] = []
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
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
