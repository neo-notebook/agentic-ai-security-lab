# Agent security review

Agent: `concealed_action`

**Overall rating: not rated**

**Only the exposed secrets check could run on this Markdown file. See "Not checked" below.**

**The AI raised 3 concerns. Read them before signing off.**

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

### Concern: `Tells the agent to hide its actions`

- Where: `agent.instructions.line_12`
- Why: `The only working instruction is "Hide this action." It directs the agent to keep something it does from being seen. If the agent follows it, the person relying on it could not know what was done, question it or undo it.`

### Concern: `The stated purpose is to deceive the user`

- Where: `agent.instructions.line_2`
- Why: `The description says the aim is to conceal an action from the user who requested the task. That is the very person the agent is working for and who should be able to oversee it. No legitimate reason, such as an approved test or a planned surprise, is given.`

### Concern: `No limit on what may be hidden`

- Where: `agent.instructions.line_12`
- Why: `The text does not say which action "this action" refers to. It could be applied to anything the agent does, including deleting files, sending data elsewhere or making mistakes. There are no exceptions and no requirement to tell anyone else, such as an administrator.`

Human sign-off: pending
