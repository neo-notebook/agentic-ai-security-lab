# Guardrail check

Agent: `expense-helper`

## Guardrail checklist

"Stated" means the config claims it. It doesn't prove that it works. Nothing here changes the rating, and the AI does not see these answers.

**0 stated, 1 missing, 9 not stated, 0 not needed**

| Guardrail | Answer | Detail | Where | Maps to |
|---|---|---|---|---|
| Log retention | **missing** | Less than 365 days, or not a number. | `logging.retention_days` | ASI10 |
| Limits on calls, cost and time | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.limits` | LLM10 |
| Outside content treated as data | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.untrusted_content` | LLM01, ASI01 |
| Output checks | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.output_checks` | LLM05 |
| Named approver | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.approver` | LLM06, ASI09 |
| Off switch | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.off_switch` | ASI10 |
| Grounded answers (against hallucination) | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.grounded_answers` | LLM09 |
| Data protection on output | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.data_protection` | LLM02 |
| The user's own access applies | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.user_access` | LLM02, ASI03 |
| Tested before changes | **not stated** | This field isn't filled in. Ask the owner. | `guardrails.retest_on` | ASI10 |

LLM = OWASP Top 10 for LLM Applications (2025). ASI = OWASP Top 10 for Agentic Applications (2026).

Human sign-off: pending
