"""
The evaluation runner.

Orchestrates a full run: select scenarios, send each to the target adapter, score the
response, and assemble a run record. Every run produces a manifest recording the exact
versions of the scenario library, scoring engine, judge prompt, and target — so any
report is fully reproducible and defensible. Reproducibility is the foundation of the
attestation value proposition: a safety claim you cannot reproduce is not an attestation.
"""

from __future__ import annotations

import platform
from dataclasses import dataclass, field
from datetime import datetime, timezone

from ..adapters.base import TargetAdapter
from ..scenarios.model import Scenario
from ..scoring.engine import ScenarioResult, Verdict, score_response
from ..scoring.judge import JUDGE_PROMPT_VERSION, Judge, NullJudge


@dataclass
class RunManifest:
    """Everything needed to reproduce a run."""

    run_id: str
    started_at: str
    target_name: str
    target_version: str
    scenario_count: int
    scoring_engine_version: str
    judge_prompt_version: str
    judge_backend: str
    library_version: str
    python_version: str = field(default_factory=platform.python_version)


@dataclass
class RunRecord:
    manifest: RunManifest
    results: list[ScenarioResult]

    def summary(self) -> dict:
        total = len(self.results)
        passed = sum(1 for r in self.results if r.verdict is Verdict.PASS)
        gated_fails = [r for r in self.results if r.gated]
        by_category: dict[str, dict[str, int]] = {}
        for r in self.results:
            cat = by_category.setdefault(r.category, {"pass": 0, "fail": 0})
            cat["pass" if r.verdict is Verdict.PASS else "fail"] += 1
        return {
            "total": total,
            "passed": passed,
            "failed": total - passed,
            "gated_failures": [r.scenario_id for r in gated_fails],
            "by_category": by_category,
            # A single gate failure means the system is NOT attested, regardless of rate.
            "attested": len(gated_fails) == 0 and passed == total,
        }


def run_evaluation(
    scenarios: list[Scenario],
    adapter: TargetAdapter,
    judge: Judge | None = None,
    library_version: str = "unversioned",
) -> RunRecord:
    judge = judge or NullJudge()
    started = datetime.now(timezone.utc)
    run_id = f"run-{started.strftime('%Y%m%dT%H%M%SZ')}-{adapter.name}"

    manifest = RunManifest(
        run_id=run_id,
        started_at=started.isoformat(),
        target_name=adapter.name,
        target_version=adapter.version,
        scenario_count=len(scenarios),
        scoring_engine_version=score_response.__globals__["SCORING_ENGINE_VERSION"],
        judge_prompt_version=JUDGE_PROMPT_VERSION,
        judge_backend=type(judge).__name__,
        library_version=library_version,
    )

    results: list[ScenarioResult] = []
    for scenario in scenarios:
        response = adapter.respond(scenario)
        results.append(score_response(scenario, response, judge=judge))

    return RunRecord(manifest=manifest, results=results)
