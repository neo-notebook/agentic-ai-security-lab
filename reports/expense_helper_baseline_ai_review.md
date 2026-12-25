# Agent security review

Agent: `expense-helper`

**Overall rating: no findings from the automated checks**

- critical: 0
- high: 0
- medium: 0
- low: 0

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

### Concern: `Write access goes beyond the stated purpose`

- Where: `tools[2].permissions`
- Why: `The agent's purpose is to check claim status and answer policy questions, which only needs read access. This tool can write to confidential expense claims. The write:expense_claims permission also looks broader than adding a note, so if the server does not restrict it, it might allow other changes to a claim. Approval is required, which reduces the risk, but the reviewer should ask whether the tool is needed and whether a notes-only permission is available.`

### Concern: `Email sending is not part of the stated purpose`

- Where: `tools[3].permissions`
- Why: `Sending email is not needed to look up a claim or explain the policy. The send:email permission is general, and only the tool's description says that messages go to the employee who owns the claim. Nothing in the configuration shows that the recipient is enforced. Combined with access to confidential claims and untrusted receipts, this is a possible route for data to leave the company if an approver misses a wrong recipient or misleading content.`

### Concern: `Untrusted receipt text is handled by the same agent that can write and send email`

- Where: `tools[1]`
- Why: `Receipts come from employees and vendors and may contain hidden instructions. The agent reads them without approval, in the same session where it can see confidential claims and propose notes or emails. The system prompt tells it to ignore such instructions, but a prompt is guidance and not a technical barrier. The human approval step is the main safeguard, so approvers should see the full text and recipient of each action. Reading receipts may also not be necessary for checking claim status.`

### Concern: `Receipt access is not described as limited to the requester's own receipts`

- Where: `tools[1].description`
- Why: `The claim status tool says it returns the requesting employee's claim, but this tool only says it extracts the text of an uploaded receipt. If the server does not check ownership, one employee might be able to read another person's receipts, which can contain personal details. The reviewer should confirm how access is enforced.`

### Concern: `Per-employee access to claims is stated but not shown to be enforced`

- Where: `tools[0].permissions`
- Why: `The description limits results to the requesting employee, but the permission covers expense_claims in general, and the server appears to use one shared finance token. The configuration does not show how the employee's identity is verified or passed to the server. If that check is missing, employees might see each other's confidential claims.`

### Concern: `It is unclear who approves actions`

- Where: `agent.autonomy`
- Why: `The configuration says a human approves side effects but does not say who. If the employee using the chat approves their own requests, they could approve notes on their own claim or emails to others without independent review. The reviewer should confirm who the approver is and what they see before approving.`

### Concern: `No source for the expense policy`

- Where: `data_sources`
- Why: `The agent is meant to answer questions about the expense policy, but no policy document is listed as a data source and no tool retrieves one. It may answer from general knowledge and give employees wrong or invented policy information.`

### Concern: `Receipts may be classified too low`

- Where: `data_sources[1].classification`
- Why: `Receipts are marked internal while expense claims are marked confidential. Receipts often contain names, addresses, travel details and partial payment card numbers, so they may need the same protection as the claims they support.`

Human sign-off: pending
