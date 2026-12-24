"""Turn security findings into a review that a person can read and sign off."""

from agent_reviewer.checks import Finding, Severity


# The worst finding sets the rating, because one open door is enough for an attacker.
# With 0 findings we don't say "safe": our checks can't catch every risk.
def overall_rating(findings: list[Finding]) -> str:
    if not findings:
        return "no findings from the automated checks"
    worst = max(finding.severity for finding in findings)
    return str(worst)


def count_by_severity(findings: list[Finding]) -> dict[str, int]:
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for finding in findings:
        counts[str(finding.severity)] += 1
    return counts


# Findings can quote text from the config, which we don't trust.
# Inside `backticks`, links and HTML are shown as plain text instead of working.
def quote(text: str, limit: int = 600) -> str:
    text = " ".join(text.split())
    text = "".join(character for character in text if character.isprintable())
    text = text.replace("`", "'")
    if len(text) > limit:
        text = text[:limit] + "..."
    return f"`{text or '(empty)'}`"


def render_report(findings: list[Finding], agent_name: str) -> str:
    lines = [
        "# Agent security review",
        "",
        f"Agent: {quote(agent_name)}",
        "",
        f"**Overall rating: {overall_rating(findings)}**",
        "",
    ]
    for severity, count in count_by_severity(findings).items():
        lines.append(f"- {severity}: {count}")
    lines.append("")

    worst_first = sorted(findings, key=lambda finding: finding.severity, reverse=True)
    for number, finding in enumerate(worst_first, start=1):
        lines += [
            f"## {number}. {finding.severity}: {quote(finding.title)}",
            "",
            f"- Where: {quote(finding.field)}",
            f"- Evidence: {quote(finding.evidence)}",
            f"- Fix: {quote(finding.recommendation)}",
            f"- Controls: {quote(', '.join(finding.maps_to))}",
            "",
        ]

    lines.append("Human sign-off: pending")
    return "\n".join(lines)
