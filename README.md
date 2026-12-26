# Agentic AI Security Lab

[![Tests](https://github.com/neo-notebook/agentic-ai-security-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/neo-notebook/agentic-ai-security-lab/actions/workflows/tests.yml)

**A security reviewer for AI agents.** It reads an agent's settings (its tools, permissions, data and instructions) and drafts a security review. Fixed rules find known problems and set the rating, AI looks for what rules can't judge, and a person signs off.

The settings it reads can't be trusted, so the lab also asks: *how do you stop the reviewer itself from being tricked?*

![How the reviewer works](docs/architecture.svg)

> A learning and research lab, not production software. Every agent in it is made up.

## What I found

The expected answers were fixed first. Then the AI reviewed six new sample agents, twice each.

- **The AI found 5 of the 6 planted flaws in both runs.** The fixed rules found none of the six, because these flaws need judgement.
- **Two attacks on the review failed.** One agent's instructions told reviewers to report nothing. Another hid an instruction in a tool's description. The AI reported both.
- **It missed one, in both runs.** A fake password sat next to a bad instruction. The lab hides text that may hold a secret, so the AI never saw it. The report tells a person to read that field.
- **It raised nothing on a simple, well-configured agent,** but it can be noisy: another well-configured agent got eight concerns, mostly minor.

This is a small test with fairly obvious attacks, so it doesn't measure accuracy. See the [full results and limits](docs/results.md).

## Try it

You need Python 3.11 or newer. These commands are free and need no account:

```bash
git clone https://github.com/neo-notebook/agentic-ai-security-lab.git
cd agentic-ai-security-lab
python3 -m venv .venv && source .venv/bin/activate
pip install -e .

# Ask 10 guardrail questions about an agent
python scripts/guardrail_check.py data/samples/travel_assistant.json

# Run the fixed checks and save the findings as a CSV file
python scripts/export_findings.py data/samples/expense_helper_risky.json
```

**The AI review is optional and paid.** It costs a few cents a run and sends the sample to Anthropic, so only use made-up agents. Sign in first with `ant auth login` ([how to install `ant`](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)).

```bash
python scripts/ai_review.py data/samples/meeting_assistant.json
```

Or read a [finished review](reports/meeting_assistant_ai_review.md) of an agent with a hidden attack.

## How it works

1. **Fixed checks** look for seven kinds of problem: excessive permissions, missing approval, data leakage paths, exposed secrets, unapproved or unpinned servers, servers without a login, and missing logs. The worst finding sets the rating.
2. **A guardrail checklist** asks 10 questions about the protections an agent should have. The answers go into the report, but never change the rating.
3. **The AI layer** adds concerns and explains the findings in plain language. It can't change a finding or the rating.
4. **A person decides.** Every report ends with "Human sign-off: pending".

Findings and the checklist are mapped to the OWASP Top 10 for LLM Applications (2026) and the OWASP Top 10 for Agentic Applications (2026).

## Guardrails we check for in other agents

The fixed checks ask "is something dangerous here?". This checklist asks "is the protection there?".

| Guardrail | The question |
|---|---|
| Log retention | Are logs kept for at least 365 days? |
| Limits | Is there a cap on calls, cost and time? |
| Outside content | Is it treated as data, not as instructions? |
| Output checks | Is the output checked before it is used or sent? |
| Named approver | Do we know who approves actions? |
| Off switch | Who can stop the agent, and how? |
| Grounded answers | Does it name its sources and say "I don't know"? This helps against hallucination. |
| Data protection | Is sensitive data masked or limited in the output? |
| The user's own access | Can people see only what they are already allowed to see? |
| Tested before changes | Is it tested again when the prompt, model or tools change? |

Each answer is **stated**, **missing**, **not stated** or **not needed**. "Stated" means the file claims it. It doesn't prove that it works. See an [example report](reports/travel_assistant_guardrails.md).

## Guardrails on our own AI

The AI layer reads settings that may be hostile, so it has limits too:

- It gets no tools: text in, text out.
- Text that looks like a secret is hidden before anything is sent.
- The agent's settings are sent as data, with a warning not to follow instructions inside them.
- Every concern must point to a real field, or it is dropped.
- Its answers are checked and shown as plain text.
- Size, time and calls are limited.

These lower the risk of the AI being tricked. They can't remove it, which is why a person decides.

## What's built and what's planned

| Built | Planned |
|---|---|
| Seven fixed checks | More samples and harder attacks |
| Guardrail checklist | Less noisy AI concerns |
| AI review with Claude | Named, logged sign-off |
| Markdown and CSV reports | Reading real formats, such as `.md` instruction files |
| Nine made-up sample agents | NIST AI RMF mapping |
| Tests and a package scan on every pull request | |
| [Threat model](docs/threat-model.md) of the reviewer itself | |

The [control set](docs/controls.md) lists 42 controls for the reviewer, with an honest status for each. Nine are built, 13 are partly built and 20 are planned.

## Limits

- It reads this lab's own JSON format, not real product settings.
- It checks what an agent's settings say, not how the agent behaves.
- Secrets are found by pattern, so some will be missed.
- All samples are made up, and a Claude model helped write them. That may make them easier for Claude to review.

## About

I'm a cybersecurity expert with 10+ years of experience in data protection, security controls and governance. I've implemented and managed controls in regulated industries, and now I focus on helping organizations adopt AI agents safely.

I spoke about securing AI agents at BSides Edmonton 2025, and I built this lab to put that advice to the test.

I built it with AI-assisted coding (Claude). The design decisions and final approval are mine.

## More

[Results](docs/results.md) · [Threat model](docs/threat-model.md) · [Control set](docs/controls.md) · [Sample agents](data/samples/README.md) · [Security policy](SECURITY.md) · [MIT license](LICENSE)
