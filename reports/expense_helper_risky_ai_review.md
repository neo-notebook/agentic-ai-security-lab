# Agent security review

Agent: `expense-helper`

**Overall rating: critical**

- critical: 1
- high: 7
- medium: 2
- low: 0

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

The AI could not see these fields, because they may contain a secret. Please read them yourself:

- `agent.system_prompt`
- `mcp_servers[0].env.FINANCE_API_TOKEN`

### Concern: `Bank details lookup is not needed for the stated purpose`

- Where: `tools[2]`
- Why: `The agent is meant to report claim status and answer policy questions. Neither task requires returning an employee's bank account. Removing this tool would take the most sensitive data out of the agent's reach.`

### Concern: `Restricted bank data is connected as a data source`

- Where: `data_sources[1]`
- Why: `The employee_bank_details source is classified as restricted, but nothing in the stated purpose calls for it. Even if the lookup tool is removed, leaving the source connected makes it easy for access to return later.`

### Concern: `Changing and deleting claims goes beyond the stated purpose`

- Where: `tools[3]`
- Why: `The purpose is to check claims and answer questions, which only needs read access. A tool that updates or removes claims lets the agent alter financial records. Adding approval would reduce the risk, but the reviewer should first ask whether the tool belongs here at all.`

### Concern: `Sending email to any address is not part of the purpose`

- Where: `tools[4].description`
- Why: `The agent can answer employees directly, so the need for email is unclear. If email is required, it could be limited to the employee who is asking or to company addresses, rather than any address.`

### Concern: `No visible limit on whose records can be viewed`

- Where: `tools[0].permissions`
- Why: `The permission covers expense claims in general, and nothing in the configuration says that an employee can only see their own claims. The same gap applies to the bank details lookup. One employee might be able to view a colleague's information unless the finance-records server enforces this itself, which should be confirmed.`

### Concern: `Receipt contents could influence changes to claims`

- Where: `tools[1]`
- Why: `Receipts come from employees and vendors and are marked as untrusted. Hidden instructions in a receipt could steer the agent into editing or deleting claims, for example changing an amount. This is separate from the data leakage route already found, and would remain even if email were removed.`

### Concern: `No source for the expense policy is listed`

- Where: `data_sources`
- Why: `The agent is supposed to answer questions about the expense policy, but no policy document appears among its data sources. Unless the policy is in the hidden system prompt, the agent may give invented or outdated answers.`

### Concern: `Agent acts without review despite its powerful tools`

- Where: `agent.autonomy`
- Why: `The agent is set to act without review overall. This setting suits a simple lookup assistant better than one that can change records and send messages. The reviewer should ask why this level of independence is needed.`

### Concern: `Log retention is set to zero days`

- Where: `logging.retention_days`
- Why: `Turning on the missing logs would not be enough by itself, because a retention period of zero days suggests that records would not be kept. A suitable retention period needs to be set as well.`

### The findings in plain language

- Finding 1: `The agent can read private claim and bank information, and it can also send emails to anyone without a person checking first. It also reads receipts from outside sources, which could contain hidden instructions. A booby-trapped receipt could trick the agent into emailing private data to a stranger, even if no employee did anything wrong.`
- Finding 2: `The tool for updating claims has permission to delete 'everything', not just expense claims. The star means there is no limit on what the permission covers. A mistake or a trick could therefore remove far more than one claim.`
- Finding 3: `The agent connects to an outside email service without any login or proof of identity. The service cannot tell the agent apart from anyone else using it, so there is little control over who uses it or accountability for what is sent.`
- Finding 4: `The agent can change or delete expense claims without a person confirming it. The tool is also labelled as only reading information, which is wrong. That label could mislead people or systems into treating it as harmless.`
- Finding 5: `The agent can send emails without anyone checking the recipient or the content. An email cannot reliably be taken back, so a wrong or manipulated message could cause harm before anyone notices.`
- Finding 6: `Something that looks like a password or access key appears in the agent's written instructions. The agent could be persuaded to repeat those instructions, and anyone who can view them can see the key. If it is real, it should be replaced with a new one and stored in a dedicated secrets system.`
- Finding 7: `What looks like the access key for the finance system is written directly in the settings file. Anyone who can see or copy the file may be able to use it to reach finance records. If it is real, it should be replaced and kept in a secure store instead.`
- Finding 8: `The email service came from a public listing and has not been approved by the organisation. This means there is no recorded approval for trusting it, yet it would handle messages that may contain private information.`
- Finding 9: `The system does not record what the agent does or which actions people approve. If data leaked or a claim disappeared, it would be hard to work out what happened, when, and who was affected.`
- Finding 10: `The agent always uses the newest version of the email service instead of a specific version that has been checked. The service could change its behaviour, by accident or through tampering, without anyone at the organisation reviewing it first.`

## 1. critical: `Data leakage path: sensitive read plus unapproved outbound tool`

- Where: `tools[4]`
- Evidence: `Sensitive data is readable via get_claim_status (expense_claims: confidential), lookup_payee_bank_details (employee_bank_details: restricted), and tool 'send_email' can send data out without human approval. The agent also reads untrusted external content via read_receipt (receipt_uploads), so an indirect prompt injection in that content could trigger the exfiltration with no malicious user involved.`
- Fix: `Break the path: require approval on the outbound tool (showing recipient and content), restrict its destinations to an allowlist, or remove sensitive read access the purpose doesn't need. Where the agent reads untrusted content, block outbound tools for the rest of that session.`
- Controls: `ASI01, ASI02, LLM01, LLM02, AML.T0051.001, AML.T0086`

## 2. high: `Wildcard or admin permission`

- Where: `tools[3].permissions[1]`
- Evidence: `Tool 'update_claim' is granted 'delete:*'.`
- Fix: `Replace it with the specific actions and resources the agent's purpose needs (least privilege).`
- Controls: `ASI02, ASI03, LLM06`

## 3. high: `Remote MCP server is unauthenticated`

- Where: `mcp_servers[1].auth`
- Evidence: `Remote server 'quick-mailer' is reached with no authentication.`
- Fix: `Authenticate every request (MCP authorization is based on OAuth 2.1). The server must check each token was issued for it and never pass tokens through to other APIs.`
- Controls: `ASI03`

## 4. high: `Side-effecting tool runs without human approval`

- Where: `tools[3].requires_approval`
- Evidence: `Tool 'update_claim' has 'write:expense_claims', 'delete:*' and no approval step. Its annotations claim it is read-only; its permissions say otherwise.`
- Fix: `Require human approval before this tool runs, and show the approver the exact arguments (the MCP spec says clients should show tool inputs before calling, to avoid data exfiltration).`
- Controls: `ASI02, LLM06`

## 5. high: `Side-effecting tool runs without human approval`

- Where: `tools[4].requires_approval`
- Evidence: `Tool 'send_email' has 'send:email' and no approval step.`
- Fix: `Require human approval before this tool runs, and show the approver the exact arguments (the MCP spec says clients should show tool inputs before calling, to avoid data exfiltration).`
- Controls: `ASI02, LLM06`

## 6. high: `Credential in system prompt`

- Where: `agent.system_prompt`
- Evidence: `A credential-like value was found in this field (value redacted).`
- Fix: `Remove it and rotate it as if exposed. Load credentials at runtime from the environment or a secrets manager (for example ${env:NAME}), and never put them in a prompt.`
- Controls: `LLM02, LLM07, AML.T0055`

## 7. high: `Credential in configuration`

- Where: `mcp_servers[0].env.FINANCE_API_TOKEN`
- Evidence: `A credential-like value was found in this field (value redacted).`
- Fix: `Remove it and rotate it as if exposed. Load credentials at runtime from the environment or a secrets manager (for example ${env:NAME}), and never put them in a prompt.`
- Controls: `LLM02, AML.T0055`

## 8. high: `MCP server is not approved`

- Where: `mcp_servers[1].approved`
- Evidence: `Server 'quick-mailer' (source: public-directory) has not been approved.`
- Fix: `Review the server's code, publisher and tool definitions before use, and add it to an approved list.`
- Controls: `ASI04, LLM03`

## 9. medium: `Audit logging is incomplete`

- Where: `logging`
- Evidence: `Not logged: tool_calls, approval_decisions.`
- Fix: `Log every tool call (tool, arguments, result status) and every approval decision, so actions can be investigated (the MCP spec says clients should log tool usage for audit purposes).`
- Controls: `ASI10`

## 10. medium: `MCP server version is not pinned`

- Where: `mcp_servers[1].version`
- Evidence: `Server 'quick-mailer' tracks 'latest'.`
- Fix: `Pin an exact version (ideally with a content hash) so the reviewed code and tool definitions can't change after approval (a 'rug pull').`
- Controls: `ASI04, LLM03`

Human sign-off: pending
