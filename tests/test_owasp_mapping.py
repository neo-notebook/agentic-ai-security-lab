"""Checks that every LLM number means what we think it means in the 2026 list.

The titles come from https://genai.owasp.org/top-10-for-llm-applications-2026/
OWASP reorders this list between editions, so an old number can look right and
point at the wrong risk.
"""

from pathlib import Path

import pytest

from agent_reviewer.checks import load_config, run_checks
from agent_reviewer.guardrails import RULES

REPO_DIR = Path(__file__).resolve().parent.parent

LLM_2026 = {
    "LLM01": "Prompt Injection",
    "LLM02": "Sensitive Information Disclosure",
    "LLM03": "Excessive Agency",
    "LLM04": "Supply Chain",
    "LLM05": "Data and Model Poisoning",
    "LLM06": "Unbounded Consumption",
    "LLM07": "Misinformation",
    "LLM08": "Hidden Context Exposure",
    "LLM09": "Vector and Embedding Weaknesses",
    "LLM10": "Improper Output Handling",
}

EXPECTED_CHECKS = {
    "excessive_permissions": {"Excessive Agency"},
    "missing_approval": {"Excessive Agency"},
    "leakage_path": {"Prompt Injection", "Sensitive Information Disclosure"},
    "secret_in_config": {"Sensitive Information Disclosure", "Hidden Context Exposure"},
    "unvetted_mcp_server": {"Supply Chain"},
    "mcp_server_no_auth": set(),
    "missing_audit_logging": set(),
}

EXPECTED_GUARDRAILS = {
    "retention_days": set(),
    "limits": {"Unbounded Consumption"},
    "untrusted_content": {"Prompt Injection"},
    "output_checks": {"Improper Output Handling"},
    "approver": {"Excessive Agency"},
    "off_switch": set(),
    "grounded_answers": {"Misinformation"},
    "data_protection": {"Sensitive Information Disclosure"},
    "user_access": {"Sensitive Information Disclosure"},
    "retest_on": set(),
}


def titles(maps_to):
    return {LLM_2026[number] for number in maps_to if number.startswith("LLM")}


def test_fixed_checks_point_at_the_right_risks():
    # The risky sample triggers every fixed check.
    found = {}
    for finding in run_checks(load_config(REPO_DIR / "data/samples/expense_helper_risky.json")):
        found.setdefault(finding.check_id, set()).update(titles(finding.maps_to))
    assert found == EXPECTED_CHECKS


def test_only_a_secret_in_the_prompt_is_hidden_context():
    findings = run_checks(load_config(REPO_DIR / "data/samples/expense_helper_risky.json"))
    fields = {f.field for f in findings if "Hidden Context Exposure" in titles(f.maps_to)}
    assert fields == {"agent.system_prompt"}


def test_guardrails_point_at_the_right_risks():
    assert {rule.key: titles(rule.maps_to) for rule in RULES} == EXPECTED_GUARDRAILS


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "docs/controls.md",
        "docs/threat-model.md",
        "src/agent_reviewer/ai_review.py",
        "src/agent_reviewer/checks.py",
        "src/agent_reviewer/report.py",
    ],
)
def test_no_page_still_names_the_2025_list(path):
    text = (REPO_DIR / path).read_text(encoding="utf-8")
    assert "LLM Applications (2025)" not in text
    assert "LLM Applications 2025" not in text
