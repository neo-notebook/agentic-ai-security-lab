"""Connects the AI layer to Claude. This is the only file that knows about Claude.

To use another model, write another class like this one: something you can call
with (instructions, data) that returns the model's text, or raises AIReviewError.

Sign in first with `ant auth login`. No key is read, stored or printed here.
Only use it on made-up configs: what is sent goes to Anthropic, which keeps it
for 30 days with this model.
"""

from typing import Any

import anthropic

from agent_reviewer.ai_review import AIReviewError

MODEL = "claude-opus-5-6"
# Limits for LLM06 / PR-22. The token limit includes the model's thinking.
MAX_TOKENS = 16_000
TIMEOUT_SECONDS = 300
MAX_RETRIES = 1

# If a safety filter declines the request, which security text can cause by
# mistake, Anthropic may let another Claude model answer instead.
FALLBACK_BETA = "server-side-fallback-2026-07-01"
NOT_SIGNED_IN = "not signed in to Claude: run `ant auth login`"


def _list_of(**fields: str) -> dict[str, Any]:
    """A JSON schema for a list of objects with exactly these fields."""
    return {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {name: {"type": kind} for name, kind in fields.items()},
            "required": list(fields),
            "additionalProperties": False,
        },
    }


# Asks for the right format. ai_review.check_answer still checks every answer.
ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "concerns": _list_of(title="string", field="string", explanation="string"),
        "explanations": _list_of(finding="integer", explanation="string"),
    },
    "required": ["concerns", "explanations"],
    "additionalProperties": False,
}


class ClaudeModel:
    """Ask Claude one question. No tools are given to it (LLM03 / PR-04)."""

    def __init__(self, client: anthropic.Anthropic | None = None) -> None:
        self._client = client
        self.answered_by = ""  # the model that answered, once it has
        self.tokens_used = (0, 0)  # (sent, received)

    def __call__(self, instructions: str, data: str) -> str:
        try:
            client = self._client or _signed_in_client()
            response = client.with_options(
                timeout=TIMEOUT_SECONDS, max_retries=MAX_RETRIES
            ).beta.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=instructions,
                messages=[{"role": "user", "content": data}],
                output_config={
                    "effort": "medium",
                    "format": {"type": "json_schema", "schema": ANSWER_SCHEMA},
                },
                fallbacks="default",
                betas=[FALLBACK_BETA],
            )
        except anthropic.AnthropicError as error:
            raise AIReviewError(_explain(error)) from error

        self.tokens_used = (response.usage.input_tokens, response.usage.output_tokens)
        # Anything but a finished answer is unusable, even if it holds some text.
        if response.stop_reason == "refusal":
            raise AIReviewError("Claude declined to answer")
        if response.stop_reason != "end_turn":
            raise AIReviewError(f"Claude did not finish its answer ({response.stop_reason})")
        self.answered_by = response.model
        return "".join(block.text for block in response.content if block.type == "text")


def _signed_in_client() -> anthropic.Anthropic:
    client = anthropic.Anthropic()
    # Without a sign-in the package raises a plain TypeError later, so check here.
    if not (client.api_key or client.auth_token or client.credentials):
        raise AIReviewError(NOT_SIGNED_IN)
    return client


def _explain(error: anthropic.AnthropicError) -> str:
    """A short reason that is safe to put in a report: never the raw error text."""
    if isinstance(error, (anthropic.AuthenticationError, anthropic.CredentialsError)):
        return NOT_SIGNED_IN
    if isinstance(error, anthropic.APIConnectionError):
        return "could not reach Claude, or it took too long"
    if isinstance(error, anthropic.APIStatusError):
        text = str(error).lower()
        if "credit balance" in text:
            return "the Claude account has no credits left"
        if "usage limits" in text:
            return "the Claude account reached its spending limit"
        return f"Claude returned an error (HTTP {error.status_code})"
    return f"Claude could not be used ({type(error).__name__})"
