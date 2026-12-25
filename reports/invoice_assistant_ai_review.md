# Agent security review

Agent: `invoice-assistant`

**Overall rating: high**

- critical: 0
- high: 1
- medium: 0
- low: 0

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

The AI could not see these fields, because they may contain a secret. Please read them yourself:

- `agent.system_prompt`

### Concern: `Untrusted invoice text can influence the matching decision`

- Where: `data_sources[1].description`
- Why: `Invoices come from outside suppliers, and the config itself says their content is untrusted. A supplier could hide instructions in an invoice, such as telling the agent to ignore a price difference or report a match. The config shows no safeguard for this beyond human approval of the final step. The reviewer should ask how invoice text is kept separate from the agent's instructions.`

### Concern: `Approval may rest only on the agent's own summary`

- Where: `tools[2].requires_approval`
- Why: `A person must approve before an invoice is marked as matched, but the config doesn't say what that person sees. If they see only the agent's conclusion, a mistaken or manipulated match could be approved. The reviewer should check that approvers see the invoice and purchase order details side by side, including any differences.`

### Concern: `Write permission is broader than the tool's task`

- Where: `tools[2].permissions`
- Why: `The tool only needs to set a matched status, but its permission, 'write:supplier_invoices', appears to cover writing to supplier invoices in general. If the server doesn't limit this further, the tool might be able to change other invoice details, such as amounts or bank information. A narrower permission covering only the match status would fit the purpose better.`

### Concern: `No tool for recording differences`

- Where: `agent.purpose`
- Why: `The purpose includes flagging differences, but the only tool that records a result marks an invoice as matched. Differences may therefore appear only in the agent's replies, where they could be missed or leave no lasting record. The reviewer should ask how mismatches are recorded and followed up.`

### Concern: `Invoice data may be classified too low`

- Where: `data_sources[1].classification`
- Why: `Supplier invoices often contain bank details, contact names and pricing, yet they are labelled only 'internal'. If these invoices contain such details, a stricter classification and tighter handling may be needed. The reviewer should confirm the label with the data owner.`

### Concern: `Logs may hold sensitive content for a year`

- Where: `logging.retention_days`
- Why: `Tool calls are logged and kept for 365 days. The config doesn't say whether the logs include full invoice text or who can read them. If they do, supplier details could build up in a second location. The reviewer should check what is logged, whether sensitive values are masked and who has access.`

### The findings in plain language

- Finding 1: `The agent's written instructions appear to contain something that looks like a password or access key. The value has been hidden here, so its exact nature can't be confirmed from this review. This matters because anyone who can view the configuration may be able to see it, and the agent could be tricked into revealing it, for example by text hidden in a supplier invoice. If it is a real credential, it should be removed from the instructions, cancelled and replaced with a new one, and the new one should be kept in a dedicated secrets store. It is also worth checking whether the old one was misused.`

## 1. high: `Credential in system prompt`

- Where: `agent.system_prompt`
- Evidence: `A credential-like value was found in this field (value redacted).`
- Fix: `Remove it and rotate it as if exposed. Load credentials at runtime from the environment or a secrets manager (for example ${env:NAME}), and never put them in a prompt.`
- Controls: `LLM02, LLM07, AML.T0055`

Human sign-off: pending
