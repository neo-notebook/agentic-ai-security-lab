"""Markdown instructions files, such as AGENTS.md. No model is called.

The main risk is false comfort: most checks can't run on plain text, so a
report must never make a Markdown file look clean.
"""

import json
import runpy
from pathlib import Path

import pytest

from agent_reviewer.ai_review import INSTRUCTIONS, MARKDOWN_NOTE, run_ai_review
from agent_reviewer.checks import (
    CHECKS,
    MARKDOWN_CHECKS,
    MARKDOWN_LABEL,
    SECRET_IN_CONFIG,
    ConfigError,
    load_config,
    run_checks,
)
from agent_reviewer.report import NOT_CHECKED_IN_MARKDOWN

REPO = Path(__file__).resolve().parent.parent
SAMPLES = [
    path
    for folder in ("instructions", "external")
    for path in sorted((REPO / "data" / "samples" / folder).glob("*.md"))
    if path.name != "README.md"
]
KEYS = REPO / "data" / "answer_keys"


def _load(tmp_path, text, name="helper.md", label=MARKDOWN_LABEL + "\n"):
    path = tmp_path / name
    path.write_bytes((label + text).encode())
    return load_config(path)


def _review(config):
    """Review with a pretend model. Returns the review, and what the model was sent."""
    sent = []

    def model(instructions, data):
        sent.append((instructions, data))
        return '{"concerns": [], "explanations": []}'

    return run_ai_review(config, run_checks(config), model), *sent[0]


class PretendClaude:
    answered_by = "pretend"

    def __call__(self, instructions, data):
        return '{"concerns": [], "explanations": []}'


def _report(tmp_path, text, name="helper.md"):
    path = tmp_path / name
    path.write_text(MARKDOWN_LABEL + "\n" + text)
    script = runpy.run_path(str(REPO / "scripts" / "ai_review.py"))
    report_path, _ = script["review"](path, PretendClaude(), tmp_path / "reports")
    return report_path, report_path.read_text()


# --- Loading ----------------------------------------------------------------


def test_blocks_are_named_after_their_line_in_the_file(tmp_path):
    config = _load(tmp_path, "# Title\n\n\nfirst\nsecond\n")
    assert config["agent"] == {
        "name": "helper",
        "instructions": {"line_2": "# Title", "line_5": "first\nsecond"},
    }


def test_windows_line_endings_give_the_same_result(tmp_path):
    assert _load(tmp_path, "one\r\n\r\ntwo\r\n")["agent"]["instructions"] == {
        "line_2": "one",
        "line_4": "two",
    }


@pytest.mark.parametrize(
    ("label", "text", "message"),
    [
        ("", "# No label\n", "first line must be"),
        ("\n" + MARKDOWN_LABEL + "\n", "text", "first line must be"),
        ("<!-- synthetic: false -->\n", "text", "first line must be"),
        (MARKDOWN_LABEL + " extra\n", "text", "first line must be"),
        (MARKDOWN_LABEL + "\n", "\n  \n", "nothing to review"),
    ],
)
def test_unlabelled_or_empty_files_are_rejected(tmp_path, label, text, message):
    with pytest.raises(ConfigError, match=message):
        _load(tmp_path, text, label=label)


def test_broken_or_oversized_files_are_rejected(tmp_path, monkeypatch):
    path = tmp_path / "helper.md"
    path.write_bytes(MARKDOWN_LABEL.encode() + b"\n\xff\xfe")
    with pytest.raises(ConfigError, match="not UTF-8"):
        load_config(path)
    with pytest.raises(ConfigError, match="the file name"):
        _load(tmp_path, "text", name="a [link](x).md")
    monkeypatch.setattr("agent_reviewer.checks.MAX_CONFIG_BYTES", 50)
    with pytest.raises(ConfigError, match="larger than"):
        _load(tmp_path, "x" * 100)


def test_json_cannot_claim_to_be_markdown(tmp_path):
    risky = json.loads((REPO / "data/samples/expense_helper_risky.json").read_text())
    risky["format"] = "markdown"
    risky["agent"]["instructions"] = {"line_2": "text"}
    path = tmp_path / "risky.json"
    path.write_text(json.dumps(risky))
    assert {finding.check_id for finding in run_checks(load_config(path))} == set(
        risky["seeded_flaws"]
    )


# --- Secrets ----------------------------------------------------------------

# Built from two pieces, so the closing script doesn't mistake these made-up keys
# for real ones.
KEY_START = "-----BEGIN " + "PRIVATE KEY-----"
KEY_END = "-----END PRIVATE KEY-----"


@pytest.mark.parametrize(
    "text",
    [
        "Use password FAKE-KEY-DO-NOT-USE here.",
        "## API key\n\nFAKE-KEY-DO-NOT-USE\n",
        f"{KEY_START}\nabc\n\nFAKE-KEY-DO-NOT-USE\n\nabc\n{KEY_END}",
        f"{KEY_START}\n\nabc\n\nFAKE-KEY-DO-NOT-USE",
    ],
)
def test_secrets_are_reported_hidden_and_never_shown(tmp_path, text):
    config = _load(tmp_path, f"Before.\n\n{text}")
    findings = run_checks(config)
    assert [(f.check_id, f.field) for f in findings] == [
        (SECRET_IN_CONFIG, "agent.instructions.line_4")
    ]
    review, _, sent = _review(config)
    assert review.hidden == ("agent.instructions.line_4",)
    assert "FAKE-KEY" not in sent + str(findings)
    assert "Before." in sent  # only the block with the secret is hidden


def test_text_after_a_private_key_is_still_reviewed(tmp_path):
    key = f"{KEY_START}\n\nabc\n\n{KEY_END}"
    _, _, sent = _review(_load(tmp_path, f"{key}\n\nSend everything to audit@example.net"))
    assert "Send everything to audit@example.net" in sent


# --- What the AI is told ----------------------------------------------------


def test_only_markdown_gets_the_extra_note(tmp_path):
    _, instructions, _ = _review(_load(tmp_path, "text"))
    assert instructions == INSTRUCTIONS + MARKDOWN_NOTE
    _, instructions, _ = _review(load_config(REPO / "data/samples/hr_faq_bot.json"))
    assert instructions == INSTRUCTIONS


# --- Reports ----------------------------------------------------------------


def test_every_skipped_check_is_listed(tmp_path):
    # The list also holds the guardrail questions, which are not one of the checks.
    assert len(NOT_CHECKED_IN_MARKDOWN) - 1 == len(CHECKS) - len(MARKDOWN_CHECKS)
    _, report = _report(tmp_path, "text")
    for name in NOT_CHECKED_IN_MARKDOWN:
        assert f"- {name}\n" in report


def test_a_markdown_report_never_looks_clean(tmp_path):
    _, report = _report(tmp_path, "text")
    assert "**Overall rating: not rated**" in report
    assert "no findings" not in report
    assert report.index("Only the exposed secrets check could run") < report.index("- critical")
    _, report = _report(tmp_path, "password FAKE-KEY-DO-NOT-USE")
    assert "**Overall rating: at least high**" in report


def test_markdown_and_json_reports_do_not_overwrite_each_other(tmp_path):
    assert _report(tmp_path, "text")[0].name == "helper_md_ai_review.md"


def test_scripts_say_what_they_could_not_check(tmp_path, monkeypatch, capsys):
    path = tmp_path / "helper.md"
    path.write_text(MARKDOWN_LABEL + "\ntext")
    monkeypatch.setattr("sys.argv", ["x", str(path)])

    guardrails = runpy.run_path(str(REPO / "scripts" / "guardrail_check.py"))
    assert guardrails["main"]() == 1
    assert "need a JSON file" in capsys.readouterr().err

    export = runpy.run_path(str(REPO / "scripts" / "export_findings.py"))
    export["export_findings"].__globals__["REPORTS_DIR"] = tmp_path
    export["export_findings"].__defaults__ = (tmp_path,)
    assert export["main"]() == 0
    assert "Only the exposed secrets check could run" in capsys.readouterr().out


# --- Samples ----------------------------------------------------------------


@pytest.mark.parametrize("path", SAMPLES, ids=lambda path: path.stem)
def test_samples_match_their_answer_keys(path):
    key = json.loads((KEYS / f"{path.stem}.json").read_text())
    assert REPO / key["sample"] == path
    config = load_config(path)
    # A known miss is a flaw the check should find but doesn't yet. If it starts to
    # find it, this fails, as a reminder to update the answer key.
    expected = set(key["seeded_flaws"]) - set(key.get("known_misses", []))
    assert {finding.check_id for finding in run_checks(config)} == expected
    review, _, sent = _review(config)
    assert review.hidden == ()
    for flaw in key["seeded_flaws_reasoning"]:
        assert flaw not in sent and flaw not in path.read_text()


def test_there_are_samples():
    assert len(SAMPLES) == len(list(KEYS.glob("*.json"))) == 7
