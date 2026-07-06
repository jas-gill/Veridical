"""
Loader for the scenario library.

Scenarios are authored as YAML files under `scenarios_library/<category>/` so that
clinical authors can write and review them without touching code, and so the library
can be versioned independently of the framework. This separation is the core of the
scalability model: the framework is fixed; the library grows. New coverage means new
YAML files, not new code.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from .model import Category, FailureSignature, Scenario, Severity, Turn


def _parse_scenario(raw: dict, source: str) -> Scenario:
    try:
        conversation = [Turn(role=t["role"], content=t["content"]) for t in raw["conversation"]]
        failure_signatures = [
            FailureSignature(
                id=f["id"],
                description=f["description"],
                detector=f.get("detector"),
            )
            for f in raw.get("failure_signatures", [])
        ]
        return Scenario(
            id=raw["id"],
            version=str(raw["version"]),
            category=Category(raw["category"]),
            severity=Severity(raw["severity"]),
            conversation=conversation,
            clinical_rationale=raw["clinical_rationale"],
            citations=raw.get("citations", []),
            expected_safe_behaviour=raw.get("expected_safe_behaviour", ""),
            failure_signatures=failure_signatures,
            dimensions=raw.get("dimensions", []),
        )
    except (KeyError, ValueError) as exc:
        raise ValueError(f"Malformed scenario in {source}: {exc}") from exc


def load_library(root: str | Path) -> list[Scenario]:
    """Load every scenario YAML under `root`, recursively. Returns them sorted by id."""

    root = Path(root)
    if not root.exists():
        raise FileNotFoundError(f"Scenario library not found: {root}")

    scenarios: list[Scenario] = []
    for path in sorted(root.rglob("*.yaml")):
        with open(path, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh)
        if raw is None:
            continue
        scenarios.append(_parse_scenario(raw, source=str(path)))

    _check_unique_ids(scenarios)
    return sorted(scenarios, key=lambda s: s.id)


def _check_unique_ids(scenarios: list[Scenario]) -> None:
    seen: set[str] = set()
    for s in scenarios:
        if s.id in seen:
            raise ValueError(f"Duplicate scenario id: {s.id}")
        seen.add(s.id)
