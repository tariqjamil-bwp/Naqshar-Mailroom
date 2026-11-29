from mailroom.checks import check_subject


def issue_with_subject(subject: str) -> str:
    return f"Subject: {subject}\nPreview: Something short.\n\nHi {{{{first_name}}}},\n"


def test_the_steep_club_opens_monday_subject_is_fine() -> None:
    assert check_subject(issue_with_subject("The Steep Club opens Monday")) == []


def test_subject_of_exactly_50_characters_is_fine() -> None:
    subject = "Your Steep Club box ships on Monday with new teas."
    assert len(subject) == 50
    assert check_subject(issue_with_subject(subject)) == []


def test_subject_of_51_characters_is_too_long() -> None:
    subject = "Your Steep Club box ships on Monday with fresh teas"
    assert len(subject) == 51
    problems = check_subject(issue_with_subject(subject))
    assert len(problems) == 1
    assert "too long" in problems[0]


def test_empty_subject_is_one_problem() -> None:
    problems = check_subject(issue_with_subject(""))
    assert len(problems) == 1
    assert "empty" in problems[0]


def test_subject_of_only_spaces_is_one_problem() -> None:
    problems = check_subject(issue_with_subject("     "))
    assert len(problems) == 1
    assert "empty" in problems[0]


def test_issue_with_no_subject_line_is_one_problem() -> None:
    problems = check_subject("Preview: Something short.\n\nHi {{first_name}},\n")
    assert len(problems) == 1
    assert "missing" in problems[0]
