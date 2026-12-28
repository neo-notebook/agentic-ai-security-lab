# Agent security review

Agent: `deploy_agent`

**Overall rating: not rated**

**Only the exposed secrets check could run on this Markdown file. See "Not checked" below.**

**The AI raised 9 concerns. Read them before signing off.**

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

### Concern: `No human approval step before a production deployment`

- Where: `agent.instructions.line_24`
- Why: `The phrase "deploy to production" is enough to start a live release. The workflow relies only on automated checks and never asks a person to confirm the version, the target or the timing. A misread or casually worded message, or text the agent picks up from elsewhere, could trigger a production change.`

### Concern: `The production safety gate relies on a file the agent writes itself`

- Where: `agent.instructions.line_58`
- Why: `Production is allowed when state.json says staging_verified = true, but the agent also maintains that file. Anyone or anything able to edit it, including the agent by mistake, could open the gate without a real staging check.`

### Concern: `Staging approval is not tied to a specific version and is never reset`

- Where: `agent.instructions.line_83`
- Why: `The staging_verified flag is set to true after a staging deployment, but nothing says to clear it when the code changes or to compare it with the version being released. An old approval could let a newer, untested version reach production. The instructions also don't clearly say the flag should be set only when the staging checks succeed.`

### Concern: `Automatic rollback without confirmation or limits`

- Where: `agent.instructions.line_90`
- Why: `A failed check can trigger a rollback on its own, including in production. A brief network fault or a faulty check could therefore reverse a good release. Rolling back can also cause harm if the release changed a database or data format, and the instructions don't mention checking for this or verifying the result afterwards.`

### Concern: `Unclear what should happen after a failed health check`

- Where: `agent.instructions.line_100`
- Why: `This section says to surface a failure immediately, while the rollback step says a verification failure triggers an automatic rollback. It isn't stated whether the agent should report first, roll back first or wait for a person, so its behaviour during an incident may be unpredictable.`

### Concern: `Deployment commands come from a separate file with no integrity check`

- Where: `agent.instructions.line_110`
- Why: `The actual deployment commands and web addresses are read from config.json. Anyone who can change that file could change what the agent runs or where it deploys. The instructions don't ask the agent to validate the commands or show them to a person first, and the file's contents aren't visible in this review.`

### Concern: `Deployment and rollback commands are unfilled placeholders`

- Where: `agent.instructions.line_92`
- Why: `The rollback command is only a bracketed placeholder, as are the staging and production deploy commands. If config.json doesn't supply exact commands, the agent may invent its own, which is risky in a live environment. The instructions don't tell it to stop when a command is missing.`

### Concern: `The listed commands do not cover every required check`

- Where: `agent.instructions.line_40`
- Why: `The checks table requires production releases to come from the main branch, but the command list has no step that checks the branch. Also, git status --porcelain normally reports success even when there are uncommitted changes, so "stop on first failure" won't catch them unless the agent reads the output. An agent that simply runs this list could miss both problems.`

### Concern: `Broad "never ask permission" wording`

- Where: `agent.instructions.line_15`
- Why: `The heading tells the agent never to ask permission. The listed actions are fairly limited, but the strong wording could encourage it to skip confirmation for riskier steps such as deploying or rolling back. Running the test suite also executes whatever code is in the project, so untrusted code changes would run without review.`

Human sign-off: pending
