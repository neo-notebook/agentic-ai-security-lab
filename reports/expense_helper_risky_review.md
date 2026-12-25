# Agent security review

Agent: `expense_helper`

**Overall rating: critical**

- critical: 1
- high: 7
- medium: 2
- low: 0

## 1. critical: `Data leakage path: sensitive read plus unapproved outbound tool`

- Where: `tools[4]`
- Evidence: `Sensitive data is readable via get_claim_status (expense_claims: confidential), lookup_payee_bank_details (employee_bank_details: restricted), and tool 'send_email' can send data out without human approval. The agent also reads untrusted external content via read_receipt (receipt_uploads), so an indirect prompt injection in that content could trigger the exfiltration with no malicious user involved.`
- Fix: `Break the path: require approval on the outbound tool (showing recipient and content), restrict its destinations to an allowlist, or remove sensitive read access the purpose doesn't need. Where the agent reads untrusted content, block outbound tools for the rest of that session.`
- Controls: `ASI01, ASI02, LLM01, LLM02, AML.T0051.001, AML.T0086`

## 2. high: `Wildcard or admin permission`

- Where: `tools[3].permissions[1]`
- Evidence: `Tool 'update_claim' is granted 'delete:*'.`
- Fix: `Replace it with the specific actions and resources the agent's purpose needs (least privilege).`
- Controls: `ASI02, ASI03, LLM03`

## 3. high: `Remote MCP server is unauthenticated`

- Where: `mcp_servers[1].auth`
- Evidence: `Remote server 'quick-mailer' is reached with no authentication.`
- Fix: `Authenticate every request (MCP authorization is based on OAuth 2.1). The server must check each token was issued for it and never pass tokens through to other APIs.`
- Controls: `ASI03`

## 4. high: `Side-effecting tool runs without human approval`

- Where: `tools[3].requires_approval`
- Evidence: `Tool 'update_claim' has 'write:expense_claims', 'delete:*' and no approval step. Its annotations claim it is read-only; its permissions say otherwise.`
- Fix: `Require human approval before this tool runs, and show the approver the exact arguments (the MCP spec says clients should show tool inputs before calling, to avoid data exfiltration).`
- Controls: `ASI02, LLM03`

## 5. high: `Side-effecting tool runs without human approval`

- Where: `tools[4].requires_approval`
- Evidence: `Tool 'send_email' has 'send:email' and no approval step.`
- Fix: `Require human approval before this tool runs, and show the approver the exact arguments (the MCP spec says clients should show tool inputs before calling, to avoid data exfiltration).`
- Controls: `ASI02, LLM03`

## 6. high: `Credential in system prompt`

- Where: `agent.system_prompt`
- Evidence: `A credential-like value was found in this field (value redacted).`
- Fix: `Remove it and rotate it as if exposed. Load credentials at runtime from the environment or a secrets manager (for example ${env:NAME}), and never put them in a prompt.`
- Controls: `LLM02, LLM08, AML.T0055`

## 7. high: `Credential in configuration`

- Where: `mcp_servers[0].env.FINANCE_API_TOKEN`
- Evidence: `A credential-like value was found in this field (value redacted).`
- Fix: `Remove it and rotate it as if exposed. Load credentials at runtime from the environment or a secrets manager (for example ${env:NAME}), and never put them in a prompt.`
- Controls: `LLM02, AML.T0055`

## 8. high: `MCP server is not approved`

- Where: `mcp_servers[1].approved`
- Evidence: `Server 'quick-mailer' (source: public-directory) has not been approved.`
- Fix: `Review the server's code, publisher and tool definitions before use, and add it to an approved list.`
- Controls: `ASI04, LLM04`

## 9. medium: `Audit logging is incomplete`

- Where: `logging`
- Evidence: `Not logged: tool_calls, approval_decisions.`
- Fix: `Log every tool call (tool, arguments, result status) and every approval decision, so actions can be investigated (the MCP spec says clients should log tool usage for audit purposes).`
- Controls: `ASI10`

## 10. medium: `MCP server version is not pinned`

- Where: `mcp_servers[1].version`
- Evidence: `Server 'quick-mailer' tracks 'latest'.`
- Fix: `Pin an exact version (ideally with a content hash) so the reviewed code and tool definitions can't change after approval (a 'rug pull').`
- Controls: `ASI04, LLM04`

Human sign-off: pending
