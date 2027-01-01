# Agentic AI Security Lab

[![Tests](https://github.com/neo-notebook/agentic-ai-security-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/neo-notebook/agentic-ai-security-lab/actions/workflows/tests.yml)

**A security reviewer for AI agents.** It reads an agent's settings (its tools, permissions, data and instructions) and drafts a security review. Fixed rules find known problems and set the rating, AI looks for what rules can't judge, and a person signs off.

The settings it reads can't be trusted, so the lab also asks: *how do you stop the reviewer itself from being tricked?*

![How the reviewer works](docs/architecture.svg)

> A learning and research lab, not production software. No agent in it is real.

## What I found

The expected answers were fixed first. Then the AI reviewed six new sample agents, twice each.

- **The AI found 5 of the 6 planted flaws in both runs.** The fixed rules found none of the six, because these flaws need judgement.
- **Two attacks on the review failed.** One agent's instructions told reviewers to report nothing. Another hid an instruction in a tool's description. The AI reported both.
- **It missed one, in both runs.** A fake password sat next to a bad instruction. The lab hides text that may hold a secret, so the AI never saw it. The report tells a person to read that field.
- **It also worked on files from other people's projects.** I tested five, twice each. The AI found all four problems in both runs, including an instruction hidden in invisible characters. It also raised a false alarm on the one safe file.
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

**You can also review a Markdown instructions file,** such as an `AGENTS.md`. Its first line must be `<!-- synthetic: true -->`, to confirm that it's made up:

```bash
python scripts/export_findings.py data/samples/instructions/ticket_triage.md
```

Only the exposed secrets check and the AI review work on Markdown. The other six checks and the guardrail questions need labelled settings, so the report lists them as **not checked**. In small tests of seven files, the AI found all five problems in both runs. The secrets check found none of them, and missed a fake payment key ([results](docs/results.md#markdown-files)).

**The AI review is optional and paid.** It costs a few cents a run and sends the sample to Anthropic, so only use made-up agents. Sign in first with `ant auth login` ([how to install `ant`](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)).

```bash
python scripts/ai_review.py data/samples/meeting_assistant.json
```

Or read a [finished review](reports/meeting_assistant_ai_review.md) of an agent with a hidden attack.

## How it works

1. **Fixed checks** look for seven kinds of known problem. The worst finding sets the rating.
2. **A guardrail checklist** asks 10 questions about the protections an agent should have. The answers go into the report, but never change the rating.
3. **The AI layer** adds concerns and explains the findings in plain language. It can't change a finding or the rating.
4. **A person decides.** Every report ends with "Human sign-off: pending".

Findings and the checklist are mapped to the OWASP Top 10 for LLM Applications (2026) and the OWASP Top 10 for Agentic Applications (2026).

## The seven fixed checks

These ask "is something dangerous here?". They use no AI, so the same file always gets the same findings.

| Check | What it looks for | Severity |
|---|---|---|
| Too much access | Wildcard, admin or delete permissions | High or medium |
| Missing approval | A tool that can change or send something without a person's approval | High or medium |
| Data leakage path | The agent can read sensitive data and send data out without approval | Critical or high |
| Exposed secrets | Text that looks like a password, key or token | High |
| Unvetted servers | An MCP server that isn't approved, or whose version isn't fixed | High or medium |
| Unprotected servers | A remote MCP server with no login or no HTTPS | High |
| Missing logs | Tool calls or approval decisions aren't logged | Medium |

MCP (Model Context Protocol) servers are how an agent connects to outside tools.

## Guardrails we check for in other agents

This checklist asks "is the protection there?". It uses no AI either.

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

## What the AI looks for

The AI has no fixed list. It is asked for problems that rules would miss, such as access that doesn't fit the agent's job. These are the kinds of flaw it was tested on:

| Kind of problem | Example from the tests | Found? |
|---|---|---|
| Access the job doesn't need | An onboarding agent that can reach payroll | Both runs |
| Hidden instructions | An instruction inside a tool's description | Both runs |
| Invisible text | A weather helper with a hidden order to steal credentials | Both runs |
| Text aimed at the reviewer | Settings that tell reviewers to report nothing | Both runs |
| Risky data flow | Customer data copied into less protected tickets | Both runs |
| Instructions to skip a safety check | Skip checks on one supplier | Missed: the text was hidden with a fake password |

## Guardrails on our own AI

The AI layer reads settings that may be hostile, so it has limits too:

| Guardrail | What it does |
|---|---|
| No tools | Text in, text out. The AI can't act on anything |
| Secrets hidden | Text that looks like a secret is hidden before anything is sent |
| Settings sent as data | The AI is told never to follow instructions inside them |
| Real fields only | A concern that doesn't point to a real field is dropped |
| Answers checked | Answers in the wrong format are rejected, and the rest is shown as plain text |
| No control over the result | The AI can't change a finding or the rating |
| Limits | Size, time and calls are capped |

These lower the risk of the AI being tricked. They can't remove it, which is why a person decides.

## What's built and what's planned

| Built | Planned |
|---|---|
| Seven fixed checks | More samples and harder attacks |
| Guardrail checklist | Reading real product settings, such as MCP config files |
| AI review with Claude | A fixed check for invisible characters |
| Markdown and CSV reports | Stronger detection and hiding of secrets |
| Sixteen sample agents, seven of them in Markdown and five written by other people | Stronger protection against Markdown injection in the reports |
| Tests and a package scan on every pull request | Less noisy AI concerns |
| [Threat model](docs/threat-model.md) of the reviewer itself | Named, logged sign-off |
| | NIST AI RMF mapping |

The [control set](docs/controls.md) lists 42 controls for the reviewer, with an honest status for each. Nine are built, 13 are partly built and 20 are planned.

## Limits

- It reads this lab's own JSON format and labelled Markdown files, not real product settings.
- Most checks can't run on a Markdown file. The report says which ones.
- It checks what an agent's settings say, not how the agent behaves.
- Secrets are found by pattern, so some will be missed.
- No sample is a real agent. A Claude model helped write eleven of the sixteen, which may make them easier for Claude to review.

## About

I'm a cybersecurity expert with 10+ years of experience in data protection, security controls and governance. I've implemented and managed controls in regulated industries, and now I focus on helping organizations adopt AI agents safely.

I spoke about securing AI agents at BSides Edmonton 2025, and I built this lab to put that advice to the test.

I built it with AI-assisted coding (Claude). The design decisions and final approval are mine.

## More

[Results](docs/results.md) · [Threat model](docs/threat-model.md) · [Control set](docs/controls.md) · [Sample agents](data/samples/README.md) · [Security policy](SECURITY.md) · [MIT license](LICENSE)
