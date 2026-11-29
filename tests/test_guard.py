import io
import json

import pytest

from mailroom.commands import main


def run_guard(monkeypatch: pytest.MonkeyPatch, payload: dict[str, object]) -> int:
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    return main(["guard"])


def test_allows_example_com_and_resend_dev(monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {
        "tool_name": "send-email",
        "tool_input": {"to": ["a@example.com"], "cc": ["b@resend.dev"], "bcc": []},
    }
    assert run_guard(monkeypatch, payload) == 0


def test_refuses_a_gmail_recipient_with_exit_2_and_a_reason(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    payload = {
        "tool_name": "send-email",
        "tool_input": {"to": ["sara@gmail.com"], "cc": [], "bcc": []},
    }
    assert run_guard(monkeypatch, payload) == 2
    assert "sara@gmail.com" in capsys.readouterr().err


def test_refuses_a_bad_bcc_address(monkeypatch: pytest.MonkeyPatch) -> None:
    payload = {
        "tool_name": "send-email",
        "tool_input": {"to": ["a@example.com"], "cc": [], "bcc": ["x@example.org"]},
    }
    assert run_guard(monkeypatch, payload) == 2


def test_checks_every_address_in_a_batch(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    payload = {
        "tool_name": "send-batch-emails",
        "tool_input": {
            "emails": [
                {"to": ["a@example.com"]},
                {"to": ["sara@gmail.com"]},
            ]
        },
    }
    assert run_guard(monkeypatch, payload) == 2
    assert "sara@gmail.com" in capsys.readouterr().err


def test_another_tool_is_allowed(monkeypatch: pytest.MonkeyPatch) -> None:
    assert run_guard(monkeypatch, {"tool_name": "Bash", "tool_input": {}}) == 0
