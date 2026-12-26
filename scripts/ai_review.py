"""Review an agent config with the fixed checks and Claude, and save the report.

How to run it (from the repo folder, with the virtual environment on):

    python scripts/ai_review.py data/samples/expense_helper_risky.json

THIS COSTS MONEY: each run makes one paid call to Claude. Sign in first with
`ant auth login`. Only use made-up configs, because they are sent to Anthropic.

The report is saved in the reports/ folder, named after the config file.
"""

import argparse
import sys
from dataclasses import replace
from pathlib import Path

from agent_reviewer.ai_review import AIReview, run_ai_review
from agent_reviewer.checks import ConfigError, InstructionsFile, load_config, run_checks
from agent_reviewer.claude_model import ClaudeModel
from agent_reviewer.guardrails import check_guardrails
from agent_reviewer.report import render_report, report_stem

# This file is in scripts/, so the repo folder is one level above it.
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


def review(
    config_path: Path, model: ClaudeModel, reports_dir: Path = REPORTS_DIR
) -> tuple[Path, AIReview]:
    """Review one config and save the report, even if the AI part fails."""
    config = load_config(config_path)
    findings = run_checks(config)
    ai_review = replace(run_ai_review(config, findings, model), model=model.answered_by)

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"{report_stem(config_path)}_ai_review.md"
    markdown = isinstance(config, InstructionsFile)
    guardrails = None if markdown else check_guardrails(config)
    report = render_report(findings, config["agent"]["name"], ai_review, guardrails, markdown)
    report_path.write_text(report + "\n", encoding="utf-8")
    return report_path, ai_review


def main() -> int:
    """Read the file name typed in the terminal, then run the review."""
    parser = argparse.ArgumentParser(description="Review an agent config with Claude (paid).")
    parser.add_argument("config", type=Path, help="path to a made-up agent file (.json or .md)")
    args = parser.parse_args()

    model = ClaudeModel()
    try:
        report_path, ai_review = review(args.config, model)
    except (ConfigError, OSError) as error:
        print(f"Could not review the config: {error}", file=sys.stderr)
        return 1

    sent, received = model.tokens_used
    print(f"Saved the report to {report_path}")
    print(f"Tokens used: {sent} sent, {received} received")
    if ai_review.error:
        print(f"The AI part did not work: {ai_review.error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
