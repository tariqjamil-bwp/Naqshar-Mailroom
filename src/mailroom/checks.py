MAX_SUBJECT_LENGTH = 50


def check_subject(issue_text: str) -> list[str]:
    """Return the problems with the Subject line; an empty list means it is fine."""
    for line in issue_text.splitlines():
        if line.startswith("Subject:"):
            subject = line.removeprefix("Subject:").strip()
            if not subject:
                return ["Subject is empty"]
            if len(subject) > MAX_SUBJECT_LENGTH:
                message = (
                    f"Subject is too long: {len(subject)} characters, "
                    f"the limit is {MAX_SUBJECT_LENGTH}"
                )
                return [message]
            return []
    return ["Subject line is missing"]
