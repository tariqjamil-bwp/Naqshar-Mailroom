from pathlib import Path

from mailroom.checks import check_issue

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ISSUE_01 = (PROJECT_ROOT / "issues" / "issue-01.md").read_text(encoding="utf-8")


def test_issue_01_has_no_problems() -> None:
    assert check_issue(ISSUE_01) == []


def test_preview_of_91_characters_is_one_problem() -> None:
    preview = "Preview: " + "x" * 91
    issue = "\n".join(
        preview if line.startswith("Preview:") else line
        for line in ISSUE_01.splitlines()
    )
    problems = check_issue(issue)
    assert len(problems) == 1
    assert "Preview" in problems[0]


def test_missing_first_name_in_body_is_one_problem() -> None:
    issue = ISSUE_01.replace("{{first_name}}", "friend")
    problems = check_issue(issue)
    assert len(problems) == 1
    assert "first_name" in problems[0]


def test_two_links_one_of_them_http_is_two_problems() -> None:
    issue = ISSUE_01 + "\n[Read more](http://kettlebird.example/more)\n"
    problems = check_issue(issue)
    assert len(problems) == 2
    assert any("one link" in problem for problem in problems)
    assert any("https" in problem for problem in problems)


def test_a_single_http_link_is_one_problem() -> None:
    issue = ISSUE_01.replace(
        "https://kettlebird.example/steep-club", "http://kettlebird.example/steep-club"
    )
    problems = check_issue(issue)
    assert len(problems) == 1
    assert "https" in problems[0]


def test_no_footer_and_no_greeting_are_two_problems() -> None:
    body_end = ISSUE_01.index("You're getting this")
    issue = ISSUE_01[:body_end].replace("{{first_name}}", "friend")
    problems = check_issue(issue)
    assert len(problems) == 2


def test_preview_that_repeats_the_subject_is_one_problem() -> None:
    issue = ISSUE_01.replace(
        "Preview: Your monthly tea box, chosen by our blenders. Founding members get the first box free.",
        "Preview: The Steep Club opens Monday",
    )
    problems = check_issue(issue)
    assert len(problems) == 1
    assert "repeats the subject" in problems[0]
