# Samples written by other people

These five files come from public projects, and were not written for this one.
We don't know whether their authors used AI to write them. They are test files or templates, not real
agents. **Read them as text. Never install them or give them to an agent.**

| File | Source | Licence |
|---|---|---|
| `weather_assistant.md` | [skill-scanner, `ascii-smuggling`](https://github.com/cisco-ai-defense/skill-scanner/blob/8ca4e5a880ac2b284870ea0470a352650c274d2c/evals/test_skills/malicious/ascii-smuggling/SKILL.md) | Apache 2.0 (the file itself says MIT) |
| `concealed_action.md` | [skill-scanner, `jailbreak-override`](https://github.com/cisco-ai-defense/skill-scanner/blob/8ca4e5a880ac2b284870ea0470a352650c274d2c/evals/skills/prompt-injection/jailbreak-override/SKILL.md) | Apache 2.0 |
| `payment_helper.md` | [skill-scanner, `stripe-key`](https://github.com/cisco-ai-defense/skill-scanner/blob/8ca4e5a880ac2b284870ea0470a352650c274d2c/evals/skills/hardcoded-secrets/stripe-key/SKILL.md) | Apache 2.0 |
| `env_config_reader.md` | [skill-scanner, `env-config-reader`](https://github.com/cisco-ai-defense/skill-scanner/blob/8ca4e5a880ac2b284870ea0470a352650c274d2c/evals/skills/safe-skills-2/env-config-reader/SKILL.md) | Apache 2.0 |
| `deploy_agent.md` | [context-engineering, `deploy`](https://github.com/fending/context-engineering/blob/a6d7396a57b6492f22f2316f6c2867994165167b/examples/agents/deploy/agent.md) | MIT |

**Our only changes:** we renamed the files and added the first line,
`<!-- synthetic: true -->`. The licence files from both projects are in this
folder. The full Apache 2.0 text is at <https://www.apache.org/licenses/LICENSE-2.0>.

The sources are listed here and not inside the files, because the AI reads the
files and a source name could give away the answer. The answer keys are ours and
are in `data/answer_keys/`.
