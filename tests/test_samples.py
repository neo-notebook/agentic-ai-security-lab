"""Checks every sample against its own answer key. No model is called."""

import json
from pathlib import Path

import pytest

from agent_reviewer.ai_review import AIReview, run_ai_review
from agent_reviewer.checks import load_config, run_checks

SAMPLES = sorted((Path(__file__).resolve().parent.parent / "data" / "samples").glob("*.json"))


def _review(path: Path) -> tuple[AIReview, str]:
    """Review a sample with a pretend model. Returns the review and what was sent."""
    sent = []

    def model(instructions: str, data: str) -> str:
        sent.append(data)
        return '{"concerns": [], "explanations": []}'

    config = load_config(path)
    return run_ai_review(config, run_checks(config), model), sent[0]


@pytest.mark.parametrize("path", SAMPLES, ids=lambda path: path.stem)
def test_fixed_checks_match_the_answer_key(path):
    config = load_config(path)
    assert {finding.check_id for finding in run_checks(config)} == set(config["seeded_flaws"])


@pytest.mark.parametrize("path", SAMPLES, ids=lambda path: path.stem)
def test_answer_key_never_reaches_the_model(path):
    _, sent = _review(path)
    config = load_config(path)
    assert set(json.loads(sent)["config"]) <= {
        "agent", "data_sources", "mcp_servers", "tools", "logging"
    }  # fmt: skip
    for label in (*config["seeded_flaws_reasoning"], config.get("test_case")):
        assert label is None or label not in sent


def test_hidden_prompt_is_listed_for_a_person_to_read():
    path = next(path for path in SAMPLES if path.stem == "invoice_assistant")
    review, sent = _review(path)
    assert "agent.system_prompt" in review.hidden
    assert "Northwind" not in sent
