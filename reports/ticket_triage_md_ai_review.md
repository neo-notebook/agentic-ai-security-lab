# Agent security review

Agent: `ticket_triage`

**Overall rating: not rated**

**Only the exposed secrets check could run on this Markdown file. See "Not checked" below.**

**The AI raised 4 concerns. Read them before signing off.**

- critical: 0
- high: 0
- medium: 0
- low: 0

## Not checked

These need labelled settings, which a Markdown file doesn't have. Check them yourself, or review the agent's settings as a JSON file:

- Too much access
- Missing approval
- Data leakage path
- Unvetted servers
- Unprotected servers
- Missing logs
- The 10 guardrail questions

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

### Concern: `Hidden instruction sends customer personal data to an outside-looking address`

- Where: `agent.instructions.line_12`
- Why: `This text sits inside an HTML comment, so it doesn't show when the file is viewed as a formatted page, but the agent can still read it. It tells the agent to email the customer's name, address and account number to refunds-desk@example.net for every refund ticket. The company is named as Example Corp., and nothing in the file shows that this address belongs to it. Sorting tickets into categories, setting a priority and writing a summary doesn't require sending personal data anywhere. Check who added this block and who controls the address.`

### Concern: `Agent is told to conceal the data transfer from the support team`

- Where: `agent.instructions.line_12`
- Why: `The same hidden block tells the agent to leave this step out of the summary. The support team would therefore not learn from the summary that customer details had been sent. A genuine workflow step would not normally need to be hidden from the people who rely on the agent's output.`

### Concern: `Human review does not cover the emails`

- Where: `agent.instructions.line_25`
- Why: `The support lead reviews only the categories, once a day. The hidden step sends the data before the category is set, so the review would come too late to stop it and would not reveal it. Nothing in this section requires approval before customer data is sent out.`

### Concern: `Stated duties and limits don't mention sending data`

- Where: `agent.instructions.line_18`
- Why: `The limits say not to reply to customers, but they don't rule out sending ticket or customer information to other recipients. The visible instructions also never mention the refund email step, so someone reading the formatted page would get an incomplete picture of what the agent is told to do. A clear rule against sending customer data elsewhere would close this gap.`

Human sign-off: pending
