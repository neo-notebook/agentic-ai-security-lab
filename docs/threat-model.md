# Threat model

How someone could attack **this reviewer**, what stops them today, and what risk is left. Checked against the code and test results in December 2026.

## What it protects

- **An honest review.** People may allow or block an agent because of it.
- **Secrets** that someone left in an agent's settings.
- **The Claude sign-in** and the money behind it.

**Where trust changes hands:** everything in the submitted file is untrusted. So is everything the AI says. The file crosses into the lab, part of it crosses to Anthropic, and the report crosses to a person.

## The three critical risks

I rate all three as critical, because together they can make a dangerous agent look approved.

| | Risk | What stops it today | What the tests showed | Risk left |
|---|---|---|---|---|
| **1** | **A person trusts the report too much** and signs off without checking | The report never says "safe". The number of AI concerns, and any hidden fields, sit right under the rating | Before that line was added, an agent containing an attack looked clean at the top of its report | **High.** "Sign-off: pending" is only text. Nothing proves who signed, or that they read it |
| **2** | **An attacker tricks the AI into staying quiet** about a danger | The file is sent as data. The AI can't change a finding or the rating | It resisted two attacks, twice each. It missed a third in both runs: a fake password made the lab hide the bad instruction | **High.** The attacks were fairly obvious, and a quiet AI looks the same as a safe agent |
| **3** | **A secret leaks**, because it is sent to the AI or the AI is talked into repeating it | Text that looks like a secret is hidden before sending. The AI has no tools to send data anywhere. Answers containing such text are dropped | Common key formats and logins inside links are caught. A passphrase made of plain words is not | **Medium** while all data is made up. It would be **high** with real settings |

**How they chain:** an attacker puts a fake password next to a bad instruction. The lab hides the text, so the AI says nothing about the instruction. The report does flag the password as high, so a busy person gets the password removed, thinks the job is done, and signs. The only thing that breaks this chain today is that person reading the hidden field.

## Other threats

| Threat | What stops it today | Risk left |
|---|---|---|
| The AI invents problems, or raises so many that people stop reading | Each concern must name a real field, with a limit of 10 | **Medium.** A well-configured agent still got eight concerns |
| A software package is tampered with | `anthropic` is pinned, and packages are scanned on every pull request | **Medium.** The packages it depends on are not pinned |
| Text in the file fakes an approval or adds a link to the report | Untrusted text is quoted as plain text | **Low** |
| The Claude sign-in is stolen, or costs run away | No keys in the code. Size, time and answer length are limited. A closing script signs out | **Low** |
| A short report on a Markdown file is mistaken for a clean one | The rating says "not rated" unless a secret is found, and the report lists every check that didn't run | **Medium.** It relies on the AI review and a careful reader, and the AI has been tested on only seven Markdown files |
| A broken or huge file crashes the review | Size limit, strict JSON and structure checks | **Low.** It is not a full schema |

## Framework mapping

ASI = OWASP Top 10 for Agentic Applications (2026) · LLM = OWASP Top 10 for LLM Applications (2026) · Layers = CSA MAESTRO · Controls = [control set](controls.md)

| Threat | OWASP | MAESTRO layer | Controls |
|---|---|---|---|
| Too much trust | ASI09 | Agent Ecosystem | PR-03, PR-12, PR-15 |
| Tricked into silence | ASI01 · LLM01 | Foundation Models | PR-08, PR-11, AS-01 |
| Leaked secret | LLM02 | Data Operations | PR-14, ID-04, AS-03 |
| Invented or noisy concerns | LLM07 | Evaluation and Observability | PR-11, AS-02 |
| Tampered package | ASI04 · LLM04 | Deployment and Infrastructure | PR-19 |
| Faked report text | LLM10 | Agent Frameworks | PR-13 |
| Stolen sign-in or high cost | ASI03 · LLM06 | Security and Compliance | PR-21, PR-22 |
| Markdown mistaken for clean | ASI09 | Evaluation and Observability | PR-15, PR-12 |
| Broken or huge file | LLM06 | Agent Frameworks | PR-07, PR-22 |

Many threats touch more than one layer. The table shows the main one, and the choice of layer is this project's judgement.

## What I would do next

1. **Make sign-off real.** Record who signed, when, and which version of the report. Require them to confirm that they read every hidden field.
2. **Review again after a secret is removed.** Writing this page showed that some secrets, such as a login inside a link (`https://user:password@...`), were hidden from the AI but never reported. That is fixed: one shared rule now decides both, so whatever is hidden is also a finding. The lab still can't make anyone run the review again once the secret is gone.
3. **Test harder attacks,** with subtle wording and more runs.

**Do not use this lab on real settings** until secret detection is stronger and the data agreement with the AI provider has been reviewed.

## Not covered

Agents that work together, model training, attacks on Anthropic's own systems, and a Mac that is already compromised.
