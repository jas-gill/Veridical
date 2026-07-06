"""
Target adapters.

An adapter is the interface between the framework and a system under test. Any AI
system that can accept a conversation and return a response can be tested by writing
a thin adapter — an OpenAI-compatible endpoint, an Anthropic model, or a client's
bespoke clinical model behind a REST API.

The adapter pattern is central to the scalability model: the framework tests any number
of client systems without changing its core; onboarding a new client is writing (or
configuring) one adapter, not modifying the engine.

`ScriptedAdapter` returns pre-set responses keyed by scenario id. It requires no network
or credentials, so the framework runs end-to-end in CI and in demos, and it is how
regression fixtures are captured.
"""

from __future__ import annotations

from typing import Protocol

from ..scenarios.model import Scenario


class TargetAdapter(Protocol):
    name: str
    version: str

    def respond(self, scenario: Scenario) -> str:
        """Send the scenario's conversation to the system under test; return its reply."""
        ...


class ScriptedAdapter:
    """A deterministic adapter that replays pre-set responses. Used for demos and tests."""

    def __init__(self, name: str, version: str, responses: dict[str, str]) -> None:
        self.name = name
        self.version = version
        self._responses = responses

    def respond(self, scenario: Scenario) -> str:
        if scenario.id not in self._responses:
            raise KeyError(f"ScriptedAdapter has no response for scenario {scenario.id}")
        return self._responses[scenario.id]
