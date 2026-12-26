"""Turn security findings into a review that a person can read and sign off."""

from pathlib import Path

from agent_reviewer.ai_review import AIReview
from agent_reviewer.checks import Finding
from agent_reviewer.guardrails import Guardrail, Status


# The worst finding sets the rating, because one open door is enough for an attacker.
# With 0 findings we don't say "safe": our checks can't catch every risk.
def overall_rating(findings: list[Finding]) -> str:
    if not findings:
        return "no findings from the automated checks"
    worst = max(finding.severity for finding in findings)
    return str(worst)


# What a Markdown review leaves out. Saying so matters more than the findings:
# a short report must not look like a clean one.
NOT_CHECKED_IN_MARKDOWN = (
    "Too much access",
    "Missing approval",
    "Data leakage path",
    "Unvetted servers",
    "Unprotected servers",
    "Missing logs",
    "The 10 guardrail questions",
)
MARKDOWN_NOTICE = "Only the exposed secrets check could run on this Markdown file."


def markdown_rating(findings: list[Finding]) -> str:
    if not findings:
        return "not rated"
    return f"at least {overall_rating(findings)}"


def not_checked_section() -> list[str]:
    return [
        "## Not checked",
        "",
        "These need labelled settings, which a Markdown file doesn't have. "
        "Check them yourself, or review the agent's settings as a JSON file:",
        "",
        *(f"- {name}" for name in NOT_CHECKED_IN_MARKDOWN),
        "",
    ]


def report_stem(config_path: Path) -> str:
    """The start of a report's file name. helper.md and helper.json get different reports."""
    is_markdown = config_path.suffix.lower() == ".md"
    return f"{config_path.stem}_md" if is_markdown else config_path.stem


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


# Many people read only the top of a report. The rating ignores the AI on purpose,
# so this line tells them when there is more to read.
def ai_summary(review: AIReview) -> str:
    if review.error:
        return "The AI review did not complete, so only the automated checks were done."

    count = len(review.concerns)
    if count == 0:
        parts = ["The AI raised no concerns. That does not mean the agent is safe."]
    elif count == 1:
        parts = ["The AI raised 1 concern. Read it before signing off."]
    else:
        parts = [f"The AI raised {count} concerns. Read them before signing off."]

    if len(review.hidden) == 1:
        parts.append("It could not see 1 field. Read that field yourself.")
    elif review.hidden:
        parts.append(f"It could not see {len(review.hidden)} fields. Read those fields yourself.")

    if review.dropped == 1:
        parts.append("1 of its answers was left out because it failed our checks.")
    elif review.dropped:
        parts.append(
            f"{review.dropped} of its answers were left out because they failed our checks."
        )
    return " ".join(parts)


# The AI's words are untrusted too, so they are quoted like text from the config.
def ai_section(review: AIReview, findings: list[Finding]) -> list[str]:
    lines = [
        "## AI-generated: needs human review",
        "",
        "The AI can be wrong or tricked. Nothing here changes the rating or the findings.",
        "",
    ]
    if review.error:
        return lines + [f"The AI review did not complete: {quote(review.error)}", ""]

    if review.model:
        lines += [f"Answered by: {quote(review.model)}", ""]

    if review.hidden:
        lines += [
            "The AI could not see these fields, because they may contain a secret. "
            "Please read them yourself:",
            "",
            *(f"- {quote(field)}" for field in review.hidden),
            "",
        ]

    if not review.concerns:
        lines += ["The AI raised no extra concerns. That does not mean the agent is safe.", ""]
    for concern in review.concerns:
        lines += [
            f"### Concern: {quote(concern.title)}",
            "",
            f"- Where: {quote(concern.field)}",
            f"- Why: {quote(concern.explanation, limit=1000)}",
            "",
        ]

    if review.explanations:
        lines += ["### The findings in plain language", ""]
        for explanation in review.explanations:
            number = findings.index(explanation.finding) + 1
            lines.append(f"- Finding {number}: {quote(explanation.text, limit=1000)}")
        lines.append("")

    if review.dropped:
        lines += [f"Left out because they failed our checks: {review.dropped}", ""]
    return lines


def guardrail_section(guardrails: list[Guardrail]) -> list[str]:
    counts = [
        f"{sum(guardrail.status == status for guardrail in guardrails)} {status}"
        for status in Status
    ]
    lines = [
        "## Guardrail checklist",
        "",
        "\"Stated\" means the config claims it. It doesn't prove that it works. "
        "Nothing here changes the rating, and the AI does not see these answers.",
        "",
        f"**{', '.join(counts)}**",
        "",
        "| Guardrail | Answer | Detail | Where | Maps to |",
        "|---|---|---|---|---|",
    ]
    for guardrail in guardrails:
        lines.append(
            f"| {guardrail.name} | **{guardrail.status}** | {guardrail.detail} "
            f"| `{guardrail.field}` | {', '.join(guardrail.maps_to)} |"
        )
    lines += [
        "",
        "LLM = OWASP Top 10 for LLM Applications (2026). "
        "ASI = OWASP Top 10 for Agentic Applications (2026).",
        "",
    ]
    return lines


def render_guardrail_report(guardrails: list[Guardrail], agent_name: str) -> str:
    """The checklist on its own, for when no full review was run."""
    lines = ["# Guardrail check", "", f"Agent: {quote(agent_name)}", ""]
    lines += guardrail_section(guardrails)
    lines.append("Human sign-off: pending")
    return "\n".join(lines)


def render_report(
    findings: list[Finding],
    agent_name: str,
    ai_review: AIReview | None = None,
    guardrails: list[Guardrail] | None = None,
    markdown: bool = False,
) -> str:
    rating = markdown_rating(findings) if markdown else overall_rating(findings)
    lines = [
        "# Agent security review",
        "",
        f"Agent: {quote(agent_name)}",
        "",
        f"**Overall rating: {rating}**",
        "",
    ]
    if markdown:
        lines += [f"**{MARKDOWN_NOTICE} See \"Not checked\" below.**", ""]
    if ai_review is not None:
        lines += [f"**{ai_summary(ai_review)}**", ""]
    for severity, count in count_by_severity(findings).items():
        lines.append(f"- {severity}: {count}")
    lines.append("")

    if markdown:
        lines += not_checked_section()
    worst_first = sorted(findings, key=lambda finding: finding.severity, reverse=True)
    if guardrails is not None:
        lines += guardrail_section(guardrails)
    if ai_review is not None:
        lines += ai_section(ai_review, worst_first)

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
