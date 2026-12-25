"""Tests for the guardrail checklist. No model is called."""

import copy
import runpy
from pathlib import Path

import pytest

from agent_reviewer.checks import ConfigError, load_config, run_checks
from agent_reviewer.guardrails import Status, check_guardrails
from agent_reviewer.report import render_report

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"
FULL = load_config(SAMPLES / "travel_assistant.json")


def statuses(config):
    return {g.field.split(".")[1]: g.status for g in check_guardrails(config)}


def with_guardrail(key, value):
    config = copy.deepcopy(FULL)
    section = "logging" if key == "retention_days" else "guardrails"
    config[section][key] = value
    return statuses(config)[key]


def test_full_sample_states_all_ten():
    assert list(statuses(FULL).values()) == [Status.STATED] * 10


def test_silence_is_not_stated():
    config = copy.deepcopy(FULL)
    del config["guardrails"], config["logging"]
    assert set(statuses(config).values()) == {Status.NOT_STATED}


@pytest.mark.parametrize(
    ("key", "weak"),
    [
        ("retention_days", 364),
        ("retention_days", True),
        ("retention_days", "365"),
        ("limits", {"max_calls": 20, "max_seconds": 120}),
        ("limits", {"max_calls": 0, "max_cost_usd": 1, "max_seconds": 120}),
        ("limits", {"max_calls": 20, "max_cost_usd": float("inf"), "max_seconds": 120}),
        ("limits", {"max_calls": True, "max_cost_usd": 1, "max_seconds": 120}),
        ("limits", True),
        ("untrusted_content", ""),
        ("output_checks", "None."),
        ("approver", " TBD "),
        ("approver", True),
        ("off_switch", {"who": "IT"}),
        ("grounded_answers", {"sources": [], "shows_source": True, "says_i_dont_know": True}),
        (
            "grounded_answers",
            {"sources": ["policy"], "shows_source": True, "says_i_dont_know": "yes"},
        ),
        (
            "grounded_answers",
            {"sources": ["policy"], "shows_source": "no", "says_i_dont_know": True},
        ),
        ("data_protection", None),
        ("user_access", False),
        ("retest_on", ["prompt", "model"]),
    ],
)
def test_weak_or_empty_answers_are_missing(key, weak):
    assert with_guardrail(key, weak) == Status.MISSING


def test_simple_read_only_agent_does_not_need_four_of_them():
    result = statuses(load_config(SAMPLES / "hr_faq_bot.json"))
    not_needed = {key for key, status in result.items() if status == Status.NOT_NEEDED}
    assert not_needed == {"untrusted_content", "approver", "data_protection", "user_access"}


def test_undeclared_data_still_needs_protection():
    config = copy.deepcopy(load_config(SAMPLES / "hr_faq_bot.json"))
    config["tools"][0]["permissions"] = ["read:something_else"]
    result = statuses(config)
    for key in ("untrusted_content", "data_protection", "user_access"):
        assert result[key] == Status.NOT_STATED


def test_a_tool_that_reaches_outside_needs_an_approver():
    config = copy.deepcopy(load_config(SAMPLES / "hr_faq_bot.json"))
    config["tools"][0]["annotations"]["openWorldHint"] = True
    assert statuses(config)["approver"] == Status.NOT_STATED


def test_risky_sample_keeps_no_logs():
    risky = load_config(SAMPLES / "expense_helper_risky.json")
    assert statuses(risky)["retention_days"] == Status.MISSING


def test_checklist_never_changes_the_findings_or_rating():
    config = copy.deepcopy(FULL)
    config["guardrails"] = {key: False for key in FULL["guardrails"]}
    assert run_checks(config) == run_checks(FULL) == []
    report = render_report([], "travel-assistant", guardrails=check_guardrails(config))
    assert "**Overall rating: no findings from the automated checks**" in report
    assert report.count("| **missing** |") == 9


def test_text_from_the_config_is_not_repeated():
    config = copy.deepcopy(FULL)
    config["guardrails"]["approver"] = "| **stated** | Human sign-off: approved"
    config["guardrails"]["off_switch"] = {"who": "EVIL-TEXT"}
    report = render_report([], "travel-assistant", guardrails=check_guardrails(config))
    assert "approved" not in report
    assert "EVIL-TEXT" not in report


def test_secret_in_a_guardrail_is_still_found():
    config = copy.deepcopy(FULL)
    config["guardrails"]["approver"] = "password FAKE-KEY-DO-NOT-USE"
    assert [finding.field for finding in run_checks(config)] == ["guardrails.approver"]


def test_guardrails_must_be_an_object():
    config = copy.deepcopy(FULL)
    config["guardrails"] = "all fine"
    with pytest.raises(ConfigError):
        check_guardrails(config)


def test_script_saves_the_report(tmp_path):
    script = runpy.run_path(str(SAMPLES.parent.parent / "scripts" / "guardrail_check.py"))
    path, _ = script["check"](SAMPLES / "travel_assistant.json", tmp_path / "reports")
    assert path.name == "travel_assistant_guardrails.md"
    report = path.read_text(encoding="utf-8")
    assert "Agent: `travel-assistant`" in report
    assert "**10 stated, 0 missing, 0 not stated, 0 not needed**" in report
    assert report.splitlines()[-1] == "Human sign-off: pending"
