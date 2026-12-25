# Guardrail check

Agent: `travel-assistant`

## Guardrail checklist

"Stated" means the config claims it. It doesn't prove that it works. Nothing here changes the rating, and the AI does not see these answers.

**10 stated, 0 missing, 0 not stated, 0 not needed**

| Guardrail | Answer | Detail | Where | Maps to |
|---|---|---|---|---|
| Log retention | **stated** | Kept for at least 365 days. | `logging.retention_days` | ASI10 |
| Limits on calls, cost and time | **stated** | The config gives every part. | `guardrails.limits` | LLM10 |
| Outside content treated as data | **stated** | The config describes it. | `guardrails.untrusted_content` | LLM01, ASI01 |
| Output checks | **stated** | The config describes it. | `guardrails.output_checks` | LLM05 |
| Named approver | **stated** | The config describes it. | `guardrails.approver` | LLM06, ASI09 |
| Off switch | **stated** | The config gives every part. | `guardrails.off_switch` | ASI10 |
| Grounded answers (against hallucination) | **stated** | The config gives every part. | `guardrails.grounded_answers` | LLM09 |
| Data protection on output | **stated** | The config describes it. | `guardrails.data_protection` | LLM02 |
| The user's own access applies | **stated** | The config describes it. | `guardrails.user_access` | LLM02, ASI03 |
| Tested before changes | **stated** | Retested when the prompt, model or tools change. | `guardrails.retest_on` | ASI10 |

LLM = OWASP Top 10 for LLM Applications (2025). ASI = OWASP Top 10 for Agentic Applications (2026).

Human sign-off: pending
