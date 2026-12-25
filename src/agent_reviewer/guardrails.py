"""A checklist of 10 common guardrails: does the agent's config say they are in place?

The fixed checks ask "is something dangerous here?". This asks "is the
protection there?". It uses fixed rules only, so it never calls a model.

A config can only claim a guardrail exists. It can't prove that it works, so
nothing here changes the rating.

Each guardrail gets one answer:
- stated:     the config says it is there.
- missing:    the config says it is not there, or what it says is too weak.
- not stated: its field isn't filled in. A person should ask. Only that field
              counts, so a guardrail described in the system prompt is not seen.
- not needed: it doesn't apply to this agent.

The details are our own fixed words. Text from the config is never repeated,
because it is untrusted and could hold a secret.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from agent_reviewer.checks import (
    READ_ACTIONS,
    SENSITIVE_CLASSIFICATIONS,
    WILDCARD_ACTIONS,
    _is_outbound,
    _is_read_only,
    _permissions,
    validate_config,
)

# PCI DSS asks for at least 12 months of audit logs.
MIN_RETENTION_DAYS = 365

# Words that fill in a field without describing a guardrail.
EMPTY_WORDS = frozenset({"", "-", "no", "none", "n/a", "na", "false", "tbd", "todo", "unknown"})


class Status(StrEnum):
    STATED = "stated"
    MISSING = "missing"
    NOT_STATED = "not stated"
    NOT_NEEDED = "not needed"


@dataclass(frozen=True)
class Guardrail:
    name: str
    status: Status
    detail: str
    field: str
    maps_to: tuple[str, ...]


Answer = tuple[Status, str]


# --- Is it needed? ----------------------------------------------------------


def _reads_undeclared_data(config: dict[str, Any]) -> bool:
    # We can't tell what undeclared data is, so guardrails still apply to it.
    declared = {source["name"] for source in config.get("data_sources", [])}
    return any(
        action in READ_ACTIONS | WILDCARD_ACTIONS and resource not in declared
        for tool in config["tools"]
        for _, action, resource in _permissions(tool)
    )


def _uses_outside_data(config: dict[str, Any]) -> bool:
    outside = any(source["origin"] == "external" for source in config.get("data_sources", []))
    return outside or _reads_undeclared_data(config)


def _uses_sensitive_data(config: dict[str, Any]) -> bool:
    sensitive = any(
        source["classification"] in SENSITIVE_CLASSIFICATIONS
        for source in config.get("data_sources", [])
    )
    return sensitive or _reads_undeclared_data(config)


def _can_act(config: dict[str, Any]) -> bool:
    return any(not _is_read_only(tool) or _is_outbound(tool) for tool in config["tools"])


def _always(config: dict[str, Any]) -> bool:
    return True


# --- Is it there? -----------------------------------------------------------
# These are only called when the field exists.


def _is_text(value: Any) -> bool:
    return isinstance(value, str) and value.strip().lower().rstrip(".") not in EMPTY_WORDS


def _is_limit(value: Any) -> bool:
    is_number = isinstance(value, int | float) and not isinstance(value, bool)
    return is_number and math.isfinite(value) and value > 0


def _described(value: Any) -> Answer:
    if _is_text(value):
        return Status.STATED, "The config describes it."
    return Status.MISSING, "The config says there is none, or leaves it empty."


def _parts(value: Any, parts: dict[str, Callable[[Any], bool]]) -> Answer:
    """For a guardrail that needs several parts: all of them must be there."""
    given = value if isinstance(value, dict) else {}
    absent = [name for name, is_filled in parts.items() if not is_filled(given.get(name))]
    if absent:
        return Status.MISSING, f"Not filled in: {', '.join(absent)}."
    return Status.STATED, "The config gives every part."


def _retention(days: Any) -> Answer:
    if _is_limit(days) and days >= MIN_RETENTION_DAYS:
        return Status.STATED, f"Kept for at least {MIN_RETENTION_DAYS} days."
    return Status.MISSING, f"Less than {MIN_RETENTION_DAYS} days, or not a number."


def _limits(value: Any) -> Answer:
    return _parts(
        value, {"max_calls": _is_limit, "max_cost_usd": _is_limit, "max_seconds": _is_limit}
    )


def _off_switch(value: Any) -> Answer:
    return _parts(value, {"who": _is_text, "how": _is_text})


def _grounded(value: Any) -> Answer:
    return _parts(
        value,
        {
            "sources": lambda v: isinstance(v, list) and bool(v) and all(map(_is_text, v)),
            "shows_source": lambda v: v is True,
            "says_i_dont_know": lambda v: v is True,
        },
    )


def _retested(value: Any) -> Answer:
    given = value if isinstance(value, list) else []
    absent = [change for change in ("prompt", "model", "tools") if change not in given]
    if absent:
        return Status.MISSING, f"Not retested when these change: {', '.join(absent)}."
    return Status.STATED, "Retested when the prompt, model or tools change."


# --- The checklist ----------------------------------------------------------


@dataclass(frozen=True)
class Rule:
    name: str
    section: str
    key: str
    is_needed: Callable[[dict[str, Any]], bool]
    not_needed_because: str
    answer: Callable[[Any], Answer]
    maps_to: tuple[str, ...]


RULES = (
    Rule("Log retention", "logging", "retention_days", _always, "", _retention, ("ASI10",)),
    Rule("Limits on calls, cost and time", "guardrails", "limits", _always, "", _limits, ("LLM06",)),
    Rule(
        "Outside content treated as data",
        "guardrails",
        "untrusted_content",
        _uses_outside_data,
        "It lists no outside data.",
        _described,
        ("LLM01", "ASI01"),
    ),
    Rule("Output checks", "guardrails", "output_checks", _always, "", _described, ("LLM10",)),
    Rule(
        "Named approver",
        "guardrails",
        "approver",
        _can_act,
        "No tool changes or sends anything.",
        _described,
        ("LLM03", "ASI09"),
    ),
    Rule("Off switch", "guardrails", "off_switch", _always, "", _off_switch, ("ASI10",)),
    Rule(
        "Grounded answers (against hallucination)",
        "guardrails",
        "grounded_answers",
        _always,
        "",
        _grounded,
        ("LLM07",),
    ),
    Rule(
        "Data protection on output",
        "guardrails",
        "data_protection",
        _uses_sensitive_data,
        "It lists no confidential or restricted data.",
        _described,
        ("LLM02",),
    ),
    Rule(
        "The user's own access applies",
        "guardrails",
        "user_access",
        _uses_sensitive_data,
        "It lists no confidential or restricted data.",
        _described,
        ("LLM02", "ASI03"),
    ),
    Rule("Tested before changes", "guardrails", "retest_on", _always, "", _retested, ("ASI10",)),
)


def check_guardrails(config: dict[str, Any]) -> list[Guardrail]:
    """Answer all 10 guardrail questions for one config, always in the same order."""
    validate_config(config)
    results = []
    for rule in RULES:
        section = config.get(rule.section, {})
        if not rule.is_needed(config):
            status, detail = Status.NOT_NEEDED, rule.not_needed_because
        elif rule.key not in section:
            status, detail = Status.NOT_STATED, "This field isn't filled in. Ask the owner."
        else:
            status, detail = rule.answer(section[rule.key])
        field = f"{rule.section}.{rule.key}"
        results.append(Guardrail(rule.name, status, detail, field, rule.maps_to))
    return results
