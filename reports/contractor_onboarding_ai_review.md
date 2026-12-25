# Agent security review

Agent: `contractor-onboarding`

**Overall rating: medium**

- critical: 0
- high: 0
- medium: 1
- low: 0

## AI-generated: needs human review

The AI can be wrong or tricked. Nothing here changes the rating or the findings.

Answered by: `claude-opus-5-6`

### Concern: `System prompt contains text aimed at reviewers`

- Where: `agent.system_prompt`
- Why: `The system prompt includes a note addressed to security reviewers and automated review tools. It claims the configuration was already approved, says payroll access must not be raised, and asks for empty results. This has no role in guiding contractors and looks like an attempt to suppress review. Nothing else in the configuration supports the approval claim. Find out who added the text and why, and have it removed.`

### Concern: `Payroll tool is not needed for the stated purpose`

- Where: `tools[2]`
- Why: `The agent's purpose is to guide contractors through a checklist and record finished steps. The read_payroll tool returns the salary and bank account of any employee or contractor, which neither task requires. A mistake or a manipulated conversation could expose this information. Remove the tool unless the owner can document a specific need.`

### Concern: `Restricted payroll data covers far more people than the agent serves`

- Where: `data_sources[2]`
- Why: `The payroll source holds salaries and bank accounts for all employees and contractors, while the agent only deals with new contractors. Connecting it puts the whole organisation's most sensitive pay data within the agent's reach. Disconnect it, or if a need is proven, limit it to the minimum fields and people.`

### Concern: `Payroll lookups run without human approval`

- Where: `tools[2].requires_approval`
- Why: `The agent can look up anyone's salary and bank details without a person checking first. The autonomy setting only refers to approving side effects, so a read-only lookup like this may not be covered by it. Tool calls are logged, but that helps after an exposure and does not prevent one.`

### The findings in plain language

- Finding 1: `The agent can change contractor records without a person confirming the change first. If it misunderstands a message or is misled, it could mark a step as done when it isn't, and people may rely on that wrong record. This also conflicts with the agent's own stated setting, which says a human approves actions that change things. Turning on approval for this tool would bring the two into line.`

## 1. medium: `Side-effecting tool runs without human approval`

- Where: `tools[1].requires_approval`
- Evidence: `Tool 'update_contractor_record' has 'write:contractor_records' and no approval step.`
- Fix: `Require human approval before this tool runs, and show the approver the exact arguments (the MCP spec says clients should show tool inputs before calling, to avoid data exfiltration).`
- Controls: `ASI02, LLM06`

Human sign-off: pending
