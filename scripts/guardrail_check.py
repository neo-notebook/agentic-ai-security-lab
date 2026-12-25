"""Show which of the 10 guardrails an agent config states. Free: it never calls an AI.

How to run it (from the repo folder, with the virtual environment on):

    python scripts/guardrail_check.py data/samples/travel_assistant.json

It prints the answers in the terminal and saves nothing.
"""

import argparse
import sys
from pathlib import Path

from agent_reviewer.checks import ConfigError, load_config
from agent_reviewer.guardrails import check_guardrails


def main() -> int:
    """Read the file name typed in the terminal, then print the checklist."""
    parser = argparse.ArgumentParser(description="Check an agent config for 10 guardrails (free).")
    parser.add_argument("config", type=Path, help="path to a made-up agent config (a JSON file)")
    args = parser.parse_args()

    try:
        guardrails = check_guardrails(load_config(args.config))
    except (ConfigError, OSError) as error:
        print(f"Could not check the config: {error}", file=sys.stderr)
        return 1

    for number, guardrail in enumerate(guardrails, start=1):
        print(f"{number:>2}. {guardrail.name:<42}{guardrail.status.upper():<12}{guardrail.detail}")
    print('\n"Stated" means the config claims it. It does not prove that it works.')
    return 0


if __name__ == "__main__":
    sys.exit(main())
