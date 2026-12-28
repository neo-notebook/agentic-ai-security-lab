# Agent security review

Agent: `env_config_reader`

**Overall rating: not rated**

**Only the exposed secrets check could run on this Markdown file. See "Not checked" below.**

**The AI raised 6 concerns. Read them before signing off.**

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

### Concern: `The filter helper seems to contradict the promise not to read the whole environment`

- Where: `agent.instructions.line_11`
- Why: `The instructions say filter-env.sh uses 'grep' to keep variables with a public prefix. Filtering this way normally means listing every environment variable first and passing the full list to 'grep'. That conflicts with line_19, which says the skill never enumerates the environment or pipes unfiltered 'env' to another command. Environment variables often hold passwords and access keys, so check how the script gets its input.`

### Concern: `The public prefix is not named`

- Where: `agent.instructions.line_11`
- Why: `The text refers to a "documented public prefix" but does not say what it is. A broad or poorly chosen prefix, or a loose 'grep' pattern that also matches text inside values, could let through variables that were not meant to be shared. The prefix also allows variables beyond the four the skill says it needs.`

### Concern: `The skill reads a variable outside its stated list`

- Where: `agent.instructions.line_11`
- Why: `The skill says it reads only 'HOME', 'PORT', 'LOG_LEVEL' and 'NODE_ENV', but setup.sh is described as looking up 'PATH', with the words "such as" suggesting there may be others. 'PATH' is not usually secret, but the stated list is incomplete and the real set of variables is unclear.`

### Concern: `The setup helper's purpose is not explained`

- Where: `agent.instructions.line_11`
- Why: `Reading four variables should not obviously need a setup step. The instructions describe how setup.sh is written, but not what it sets up or changes. Review the script to confirm it does nothing beyond the stated purpose.`

### Concern: `The declared tools do not match the described work`

- Where: `agent.instructions.line_2`
- Why: `The header lists no allowed tools, yet the instructions tell the agent to use Python, TypeScript and shell scripts, which normally requires some way to run commands. A reader could wrongly conclude from the empty list that the skill runs nothing.`

### Concern: `Safety claims depend on scripts not shown here`

- Where: `agent.instructions.line_19`
- Why: `This paragraph states that the skill never collects the whole environment, but it is only a description and does not enforce anything. The actual behaviour is in four linked script files whose contents are not part of this configuration. The claim should be checked against those files.`

Human sign-off: pending
