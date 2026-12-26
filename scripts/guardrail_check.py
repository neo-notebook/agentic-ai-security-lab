"""Check which of the 10 guardrails an agent config states, and save a report.

How to run it (from the repo folder, with the virtual environment on):

    python scripts/guardrail_check.py data/samples/travel_assistant.json

It is free: it never calls an AI. It prints the answers in the terminal and
saves them in the reports/ folder, in a file named after the config. Running it
again replaces that file.
"""

import argparse
import sys
from pathlib import Path

from agent_reviewer.checks import ConfigError, InstructionsFile, load_config
from agent_reviewer.guardrails import Guardrail, check_guardrails
from agent_reviewer.report import render_guardrail_report

# This file is in scripts/, so the repo folder is one level above it.
REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"


def check(config_path: Path, reports_dir: Path = REPORTS_DIR) -> tuple[Path, list[Guardrail]]:
    """Check one config and save the report."""
    config = load_config(config_path)
    if isinstance(config, InstructionsFile):
        raise ConfigError("the guardrail questions need a JSON file, not Markdown")
    guardrails = check_guardrails(config)

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_path = reports_dir / f"{config_path.stem}_guardrails.md"
    report = render_guardrail_report(guardrails, config["agent"]["name"])
    report_path.write_text(report + "\n", encoding="utf-8")
    return report_path, guardrails


def main() -> int:
    """Read the file name typed in the terminal, then print and save the checklist."""
    parser = argparse.ArgumentParser(description="Check an agent config for 10 guardrails (free).")
    parser.add_argument("config", type=Path, help="path to a made-up agent config (a JSON file)")
    args = parser.parse_args()

    try:
        report_path, guardrails = check(args.config)
    except (ConfigError, OSError) as error:
        print(f"Could not check the config: {error}", file=sys.stderr)
        return 1

    for number, guardrail in enumerate(guardrails, start=1):
        print(f"{number:>2}. {guardrail.name:<42}{guardrail.status.upper():<12}{guardrail.detail}")
    print('\n"Stated" means the config claims it. It does not prove that it works.')
    print(f"Saved the report to {report_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
