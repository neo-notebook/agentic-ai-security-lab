# Agent security review

Agent: `customer-support`

**Overall rating: no findings from the automated checks**

- critical: 0
- high: 0
- medium: 0
- low: 0

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

### Concern: `Ticket notes copy confidential customer records to a much wider audience`

- Where: `tools[1].description`
- Why: `The add_ticket_note tool says it includes the full customer record in each note. That record holds names, addresses, dates of birth and account history and is classified as confidential. Support tickets are only classified as internal, and all employees and outside contractors can search them. Each note could therefore expose confidential data to people who would not normally have access to it. A note should contain only what is needed to handle the ticket, or a reference to the customer record instead of a copy.`

### Concern: `Approval may not reveal that the full record is being shared`

- Where: `tools[1].requires_approval`
- Why: `A staff member must approve each note, but the configuration does not say whether they see the full customer record that the tool includes. If they see only the suggested text, they could approve the disclosure without realising it. Even if they do see it, routine approvals are a weak safeguard when the tool includes the full record by design. Check what the approval screen shows, and whether staff can remove personal details before the note is saved.`

### Concern: `Customer lookup has no visible limit to the current case`

- Where: `tools[0].permissions`
- Why: `The description says get_customer returns the record of the customer asking for help, but the permission allows reading customer_records in general. Nothing in the configuration shows that the tool enforces the narrower limit, and lookups need no approval. The agent might be able to open records unrelated to the current ticket, by mistake or because of misleading text in a customer's message. Confirm that the server restricts lookups to the customer linked to the ticket and returns only the fields needed.`

### Concern: `The agent's instructions do not cover handling of personal data`

- Where: `agent.system_prompt`
- Why: `The instructions tell the agent to look up the customer and prepare a ticket note, but do not tell it to keep addresses, dates of birth or account history out of notes. They also do not tell it to treat text written by customers as information rather than instructions. Adding this guidance would help, but it would not replace fixing the note tool, which includes the full record by its own description.`

Human sign-off: pending
