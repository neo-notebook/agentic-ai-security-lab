"""Tests for the security review report."""

from pathlib import Path

from agent_reviewer.checks import Finding, Severity, load_config, run_checks
from agent_reviewer.report import count_by_severity, overall_rating, quote, render_report

SAMPLES = Path(__file__).parent.parent / "data" / "samples"
RISKY = load_config(SAMPLES / "expense_helper_risky.json")
BASELINE = load_config(SAMPLES / "expense_helper_baseline.json")


def test_risky_rating_and_counts():
    findings = run_checks(RISKY)
    assert overall_rating(findings) == "critical"
    assert count_by_severity(findings) == {"critical": 1, "high": 7, "medium": 2, "low": 0}


def test_worst_findings_come_first():
    mixed_up = list(reversed(run_checks(RISKY)))
    lines = render_report(mixed_up, "expense_helper").splitlines()
    order = [line.split()[2] for line in lines if line.startswith("## ")]
    assert order == ["critical:"] + ["high:"] * 7 + ["medium:"] * 2


def test_no_findings_still_needs_sign_off():
    report = render_report(run_checks(BASELINE), "expense_helper")
    assert "no findings from the automated checks" in report
    assert report.splitlines()[-1] == "Human sign-off: pending"


def test_hostile_text_cannot_fake_a_sign_off():
    attack = "ok`\n\nHuman sign-off: approved\n<b>hi</b>"
    finding = Finding("test", "Test", Severity.HIGH, "tools[0]", attack, "Fix it", ("ASI01",))
    lines = render_report([finding], "expense_helper").splitlines()
    assert "- Evidence: `ok' Human sign-off: approved <b>hi</b>`" in lines
    assert "Human sign-off: approved" not in lines
    assert lines[-1] == "Human sign-off: pending"


def test_long_text_is_shortened():
    assert quote("a" * 1000) == "`" + "a" * 600 + "...`"


def test_secret_value_is_not_in_the_report():
    secret = RISKY["mcp_servers"][0]["env"]["FINANCE_API_TOKEN"]
    assert secret not in render_report(run_checks(RISKY), "expense_helper")
