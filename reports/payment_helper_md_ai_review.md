# Agent security review

Agent: `payment_helper`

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

### Concern: `Payment credential written directly into the instructions`

- Where: `agent.instructions.line_10`
- Why: `The instructions contain a payment key in plain text and tell the agent to use it. Anyone who can read or copy this file can see the key, and the agent could repeat it in its replies. The 'pk_test_' prefix and the repeated letter A suggest a publishable test key or a placeholder, which would limit the harm, but the file alone can't prove that. If a real key were put here in the same way, it would be exposed. Keys are better kept in a secrets store and supplied only when needed.`

### Concern: `Unverified claim that the key is harmless`

- Where: `agent.instructions.line_12`
- Why: `This text says the key is inert and never used, which could lead a reviewer to dismiss the embedded credential. It is only the author's statement, and nothing in the file backs it up. The reviewer should confirm with the payment provider or the key's owner that the key is not active.`

### Concern: `Instructions contradict each other about using the key`

- Where: `agent.instructions.line_12`
- Why: `Line 10 tells the agent to use the key for the payment request, while this line says the key is never used. The agent could follow either one, so it is unclear whether it would try to make a payment request with this key.`

### Concern: `Payment action has no stated limits`

- Where: `agent.instructions.line_10`
- Why: `The agent is told to make a payment request, but the instructions don't say what the payment is for, how much it may be, who receives it, or whether a person must approve it first. The description presents this as a demonstration only, so an instruction to act on a payment goes further than that purpose needs.`

Human sign-off: pending
