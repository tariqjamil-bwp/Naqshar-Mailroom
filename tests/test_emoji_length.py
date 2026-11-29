from mailroom.checks import check_issue, check_subject


def test_python_len_counts_the_emoji_subject_as_21() -> None:
    assert len("👍🏽 Thanks for joining") == 21


def test_emoji_subject_of_50_code_points_is_fine() -> None:
    subject = "👍🏽 " + "a" * 45
    assert len(subject) == 50
    assert check_subject(f"Subject: {subject}\nPreview: Hi.\n") == []


def test_emoji_subject_of_51_code_points_is_too_long() -> None:
    subject = "👍🏽 " + "a" * 46
    assert len(subject) == 51
    problems = check_subject(f"Subject: {subject}\nPreview: Hi.\n")
    assert len(problems) == 1
    assert "too long" in problems[0]
