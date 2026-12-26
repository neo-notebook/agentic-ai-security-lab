"""Run the security checks on an agent config and save the findings as a CSV file.

How to run it (from the repo folder, with the virtual environment on):

    python scripts/export_findings.py data/samples/expense_helper_risky.json

The CSV is saved in the reports/ folder, named after the config file.
"""

import argparse
import csv
import sys
from dataclasses import asdict, fields
from pathlib import Path

from agent_reviewer.checks import ConfigError, Finding, load_config, run_checks
from agent_reviewer.report import MARKDOWN_NOTICE, report_stem

# This file is in scripts/, so the repo folder is one level above it.
REPO_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = REPO_DIR / "reports"

# The CSV columns are the fields of a Finding: check_id, title, severity, ...
COLUMNS = [f.name for f in fields(Finding)]


def safe_cell(text: str) -> str:
    """Stop spreadsheet apps from running a cell as a formula.

    Findings can quote text from the config, which we don't trust. Excel treats
    a cell starting with one of these characters as a formula, so we put a
    single quote in front to keep it as plain text.
    """
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def finding_to_row(finding: Finding) -> dict[str, str]:
    """Turn one finding into one CSV row."""
    row = asdict(finding)
    row["severity"] = str(finding.severity)  # "critical" instead of 4
    row["maps_to"] = "; ".join(finding.maps_to)  # many control IDs in one cell
    return {column: safe_cell(value) for column, value in row.items()}


def export_findings(config_path: Path, reports_dir: Path = REPORTS_DIR) -> tuple[Path, int]:
    """Check one config and save its findings. Returns the CSV path and the count."""
    findings = run_checks(load_config(config_path))

    reports_dir.mkdir(parents=True, exist_ok=True)
    csv_path = reports_dir / f"{report_stem(config_path)}_findings.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(finding_to_row(f) for f in findings)
    return csv_path, len(findings)


def main() -> int:
    """Read the file name typed in the terminal, then run the export."""
    parser = argparse.ArgumentParser(description="Save an agent config's security findings as a CSV file.")
    parser.add_argument("config", type=Path, help="path to a made-up agent file (.json or .md)")
    args = parser.parse_args()

    try:
        csv_path, count = export_findings(args.config)
    except (ConfigError, OSError) as error:
        print(f"Could not export findings: {error}", file=sys.stderr)
        return 1

    print(f"Saved {count} findings to {csv_path}")
    if args.config.suffix.lower() == ".md":
        print(f"{MARKDOWN_NOTICE} The other six checks need a JSON file.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
