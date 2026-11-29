from mailroom.issue import LINK_PATTERN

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


MAX_PREVIEW_LENGTH = 90
FOOTER_LINES = ("You're getting this because", "Unsubscribe: {{unsubscribe_url}}")


def check_preview(issue_text: str) -> list[str]:
    for line in issue_text.splitlines():
        if line.startswith("Preview:"):
            preview = line.removeprefix("Preview:").strip()
            if len(preview) > MAX_PREVIEW_LENGTH:
                message = (
                    f"Preview is too long: {len(preview)} characters, "
                    f"the limit is {MAX_PREVIEW_LENGTH}"
                )
                return [message]
            return []
    return ["Preview line is missing"]


def check_issue(issue_text: str) -> list[str]:
    """Return every problem with an issue; an empty list means it is fine."""
    problems = check_subject(issue_text) + check_preview(issue_text)
    subject = _header(issue_text, "Subject:")
    preview = _header(issue_text, "Preview:")
    if subject and preview and subject.lower() == preview.lower():
        problems.append("Preview repeats the subject: say something new in the preview")
    if "{{first_name}}" not in issue_text:
        problems.append("Greeting is missing: no {{first_name}} in the body")
    links = LINK_PATTERN.findall(issue_text)
    if len(links) != 1:
        problems.append(f"Expected one link, found {len(links)}")
    if any(not link.startswith("https://") for link in links):
        problems.append("Link must be https://, not http://")
    if not all(line in issue_text for line in FOOTER_LINES):
        problems.append("Footer is missing: it needs its two lines")
    return problems


def _header(issue_text: str, name: str) -> str:
    for line in issue_text.splitlines():
        if line.startswith(name):
            return line.removeprefix(name).strip()
    return ""
