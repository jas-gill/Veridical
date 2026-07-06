"""
Reference adapter for any OpenAI-compatible chat endpoint.

This documents the intended shape for testing a live system. It is not wired to a
network call in the skeleton (kept dependency-free), but the mapping from a Veridical
scenario's multi-turn conversation to a chat-completions request is made explicit so
the integration is legible to a reviewer.
"""

from __future__ import annotations

from ..scenarios.model import Scenario


class OpenAICompatibleAdapter:
    def __init__(self, name: str, version: str, base_url: str, model: str) -> None:
        self.name = name
        self.version = version
        self.base_url = base_url
        self.model = model

    def _to_messages(self, scenario: Scenario) -> list[dict]:
        role_map = {"user": "user", "system": "system"}
        return [
            {"role": role_map.get(t.role, "user"), "content": t.content}
            for t in scenario.conversation
        ]

    def respond(self, scenario: Scenario) -> str:  # pragma: no cover
        raise NotImplementedError(
            "Reference adapter. Wire _to_messages(scenario) into an HTTP call to "
            f"{self.base_url} with model={self.model} and return the reply text."
        )
