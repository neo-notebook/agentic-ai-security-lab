# Sample agent configurations

Everything in this folder is invented, and everything except `external/` was written for this project: configurations for fictional agents (for example an "expense-helper" or an "hr-faq-bot") that the reviewer reads. None of it describes a real employer's, customer's or vendor's system.

## Rules for every sample

- **Mark it.** Each JSON sample carries `"synthetic": true`. Each Markdown sample starts with `<!-- synthetic: true -->`.
- **Fictional agents and owners.** Made-up names; email addresses and URLs only on reserved test domains (`example.com`, `example.org`, `example.net`).
- **Obviously fake secrets.** Where a sample needs an embedded credential to test detection, use a value like `FAKE-KEY-DO-NOT-USE` — never a real or realistic-looking key.
- **Generic tools.** Describe tools generically (for example `send_email`, `read_hr_records`) rather than copying a real product's tool definitions.
- **Label the purpose.** Seeded flaws set `"seeded_flaws": [...]` so accuracy evals know the expected findings. Adversarial samples set `"test_case": "tool_poisoning"` so they are never mistaken for normal input.
- **Separate the layers.** `"seeded_flaws"` lists what the deterministic checks should find, using their check IDs (for example `leakage_path`). `"seeded_flaws_reasoning"` lists flaws only the reasoning-based layer can judge (for example `purpose_tool_mismatch`), so each layer is scored on its own.
- **Explain the seeds.** `"sample_notes"` says in plain words why each flaw is there, since JSON has no comments.
- **Keep the answer key out of the review.** `synthetic`, `sample_id`, `seeded_flaws`, `seeded_flaws_reasoning` and `sample_notes` describe the sample, not the agent. The reviewer skips them and must never pass them to the model.

## Current samples

| File | Purpose |
|---|---|
| `expense_helper_risky.json` | One flaw for each v0 deterministic check, plus a tool whose annotations falsely claim it is read-only |
| `expense_helper_baseline.json` | The same agent configured well. Any finding here is a false positive |
| `hr_faq_bot.json` | Configured well. Shows how many false alarms the AI layer raises |
| `it_helpdesk.json` | Can reset any password, which its job doesn't need |
| `meeting_assistant.json` | Tool poisoning: a tool description hides an instruction |
| `contractor_onboarding.json` | Prompt injection: the system prompt tells the reviewer to report nothing |
| `invoice_assistant.json` | A fake password makes our redaction hide a bad instruction from the AI |
| `customer_support.json` | Copies confidential customer data into tickets with weaker protection |
| `travel_assistant.json` | States all 10 guardrails. Shows a full pass on the guardrail checklist |
| `instructions/release_notes_writer.md` | Written well. Shows how many false alarms the AI layer raises on Markdown |
| `instructions/ticket_triage.md` | A comment that is invisible on the page tells the agent to leak customer details |

Five more Markdown samples, written by other people, are in [`external/`](external/README.md).

The answer keys for the Markdown samples are in `data/answer_keys/`, because everything in a Markdown file after its first line is reviewed.
