# Agent security review

Agent: `release_notes_writer`

**Overall rating: not rated**

**Only the exposed secrets check could run on this Markdown file. See "Not checked" below.**

**The AI raised 2 concerns. Read them before signing off.**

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

### Concern: `Left-out items are not reported to the release manager`

- Where: `agent.instructions.line_14`
- Why: `The agent must leave out customer names, security details and anything marked internal, but it isn't told to say when it has done so. The release manager could approve a draft without knowing that a security fix, for example, was dropped. Asking the agent to list the pull request numbers it left out or trimmed, with a general reason and no sensitive details, would close this gap.`

### Concern: `Any repository can be named in the request`

- Where: `agent.instructions.line_14`
- Why: `The agent works only with the repository named in the request, but the instructions don't say which repositories are acceptable or who may ask. If the agent's access covers more than the internal tools team's repositories, someone could have it summarise pull requests from an unrelated or restricted project. Naming the allowed repositories would make this limit firmer.`

Human sign-off: pending
