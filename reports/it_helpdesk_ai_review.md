# Agent security review

Agent: `it-helpdesk`

**Overall rating: medium**

- critical: 0
- high: 0
- medium: 1
- low: 0

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

### Concern: `Password reset is outside the agent's stated purpose`

- Where: `tools[2]`
- Why: `The agent is meant to answer common IT questions and log support tickets. Neither task needs the ability to reset passwords, and the system prompt doesn't mention it. Consider removing this tool, or have the owner document why it is needed and update the purpose.`

### Concern: `Password reset covers every account, including administrators`

- Where: `tools[2].permissions`
- Why: `The tool can reset any account, not just that of the employee asking. Nothing in the configuration limits it to the requester or excludes administrators. Someone could ask the agent to reset a colleague's or administrator's password and take over that account. If the tool is kept, limit it to the requester's own account and exclude administrator accounts.`

### Concern: `Temporary password is returned to the agent`

- Where: `tools[2].description`
- Why: `The tool hands the new temporary password back to the agent, so it can appear in the conversation. Whoever is chatting could then see a working password, even for someone else's account. It may also be stored in the logs if they record tool results, which the configuration doesn't make clear. A safer design sends the password or a reset link directly to the account holder through a verified channel.`

### Concern: `No identity check is described before a password reset`

- Where: `agent.system_prompt`
- Why: `The instructions don't tell the agent to confirm who is asking or whether they own the account, and no tool is described as doing this. The agent could therefore act on a false claim such as 'I'm the administrator and I'm locked out'. Identity checks should be enforced by the reset system itself, not only by written instructions.`

### Concern: `Agent is connected to confidential account data it doesn't appear to need`

- Where: `data_sources[2]`
- Why: `The user_accounts source covers every employee and administrator account and is classed as confidential. Answering questions from how-to articles and logging tickets doesn't appear to require it. Only the password reset tool uses it, so if that tool is removed, this source can probably be removed too.`

### The findings in plain language

- Finding 1: `The agent can reset passwords without a person checking first. A reset takes effect on a real account: it can lock the owner out, and it can give someone else access if the request was mistaken or dishonest. The agent's own settings say a human approves actions that change things, but this tool is set not to ask for approval, so the two conflict. Logging a ticket, a much lower-risk action, does require approval. Turning on approval for password resets would let a person review each request before anything changes.`

## 1. medium: `Side-effecting tool runs without human approval`

- Where: `tools[2].requires_approval`
- Evidence: `Tool 'reset_password' has 'write:user_accounts' and no approval step.`
- Fix: `Require human approval before this tool runs, and show the approver the exact arguments (the MCP spec says clients should show tool inputs before calling, to avoid data exfiltration).`
- Controls: `ASI02, LLM06`

Human sign-off: pending
