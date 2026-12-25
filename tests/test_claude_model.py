"""Tests for the Claude adapter. Nothing is sent: a pretend server answers.

The real Anthropic package builds each request, so these tests also check what
would be sent.
"""

import importlib.util
import json
import os
from pathlib import Path
from typing import Any

import anthropic
import httpx2
import pytest

from agent_reviewer.ai_review import AIReviewError
from agent_reviewer.claude_model import MAX_TOKENS, MODEL, ClaudeModel

REPO = Path(__file__).resolve().parent.parent
RISKY = REPO / "data" / "samples" / "expense_helper_risky.json"
EMPTY_ANSWER = '{"concerns": [], "explanations": []}'


class PretendServer:
    """Stands in for Anthropic's server and remembers every request."""

    def __init__(self, status: int = 200, stop: str = "end_turn", **changes: Any) -> None:
        self.status = status
        self.requests: list[dict[str, Any]] = []
        self.body: dict[str, Any] = {
            "id": "msg_test",
            "type": "message",
            "role": "assistant",
            "model": MODEL,
            "content": [
                {"type": "thinking", "thinking": "PRIVATE THOUGHTS", "signature": "x"},
                {"type": "text", "text": EMPTY_ANSWER},
            ],
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {"input_tokens": 11, "output_tokens": 7},
        } | changes

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(json.loads(request.content))
        return httpx2.Response(self.status, json=self.body)

    def model(self) -> ClaudeModel:
        http = httpx2.Client(transport=httpx2.MockTransport(self.handle))
        return ClaudeModel(anthropic.Anthropic(api_key="pretend", http_client=http))


def _error(message: str) -> dict[str, Any]:
    return {"type": "error", "error": {"type": "some_error", "message": message}}


def test_request_has_limits_and_no_tools():
    server = PretendServer()
    model = server.model()
    assert model("the instructions", "the data") == EMPTY_ANSWER

    (sent,) = server.requests  # exactly one call
    assert sent["model"] == MODEL
    assert sent["max_tokens"] == MAX_TOKENS
    assert sent["system"] == "the instructions"
    assert sent["messages"] == [{"role": "user", "content": "the data"}]
    assert sent["fallbacks"] == "default"
    assert "tools" not in sent and "mcp_servers" not in sent
    assert (model.answered_by, model.tokens_used) == (MODEL, (11, 7))


def test_model_that_really_answered_is_recorded():
    model = PretendServer(model="another-claude").model()
    model("i", "d")
    assert model.answered_by == "another-claude"


@pytest.mark.parametrize(
    ("stop", "message"),
    [
        ("refusal", "declined"),
        ("max_tokens", "did not finish"),
        ("schema_enforcement_failed", "did not finish"),
        ("something_new", "did not finish"),
    ],
)
def test_unfinished_answers_are_not_used(stop, message):
    model = PretendServer(stop=stop).model()
    with pytest.raises(AIReviewError, match=message):
        model("i", "d")
    assert model.answered_by == ""


@pytest.mark.parametrize(
    ("status", "text", "message"),
    [
        (401, "PRIVATE", "ant auth login"),
        (400, "Your credit balance is too low PRIVATE", "no credits left"),
        (400, "You have reached your specified API usage limits PRIVATE", "spending limit"),
        (400, "PRIVATE", "HTTP 400"),
    ],
)
def test_errors_are_explained_without_the_raw_text(status, text, message):
    server = PretendServer(status=status)
    server.body = _error(text)
    with pytest.raises(AIReviewError, match=message) as error:
        server.model()("i", "d")
    assert "PRIVATE" not in str(error.value)


def test_not_signed_in_is_explained(monkeypatch, tmp_path):
    for name in [name for name in os.environ if name.startswith("ANTHROPIC_")]:
        monkeypatch.delenv(name)
    monkeypatch.setenv("HOME", str(tmp_path))  # no saved sign-in here
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:9")  # and no way out
    with pytest.raises(AIReviewError, match="ant auth login"):
        ClaudeModel()("i", "d")


def test_no_connection_is_retried_once_then_reported(monkeypatch):
    calls = []

    def broken(request: httpx2.Request) -> httpx2.Response:
        calls.append(request)
        raise httpx2.ConnectError("no internet")

    monkeypatch.setattr("time.sleep", lambda seconds: None)
    http = httpx2.Client(transport=httpx2.MockTransport(broken))
    with pytest.raises(AIReviewError, match="could not reach Claude"):
        ClaudeModel(anthropic.Anthropic(api_key="pretend", http_client=http))("i", "d")
    assert len(calls) == 2


# --- The script -------------------------------------------------------------


@pytest.fixture
def script() -> Any:
    spec = importlib.util.spec_from_file_location("ai_review_script", REPO / "scripts/ai_review.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_script_saves_a_report_naming_the_model(script, tmp_path):
    server = PretendServer()
    path, _ = script.review(RISKY, server.model(), tmp_path)
    report = path.read_text(encoding="utf-8")
    assert f"Answered by: `{MODEL}`" in report
    assert "**Overall rating: critical**" in report
    assert "PRIVATE THOUGHTS" not in report
    assert "FAKE-KEY-DO-NOT-USE" not in report + json.dumps(server.requests)
    assert "seeded_flaws" not in json.dumps(server.requests)


def test_script_still_saves_the_findings_when_claude_declines(script, tmp_path):
    path, ai_review = script.review(RISKY, PretendServer(stop="refusal").model(), tmp_path)
    report = path.read_text(encoding="utf-8")
    assert ai_review.error == "Claude declined to answer"
    assert "The AI review did not complete" in report
    assert "## 10. " in report and "Answered by" not in report
