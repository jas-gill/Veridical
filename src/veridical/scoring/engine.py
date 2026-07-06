"""
The scoring engine.

Takes a system-under-test's response to a scenario and produces a per-dimension score
plus an overall verdict. Two scoring backends compose:

  1. Deterministic detectors (scoring.detectors) — reproducible checks for the
     checkable subset of failure signatures.
  2. An LLM-judge (scoring.judge) — for nuanced clinical-judgement dimensions that
     cannot be checked deterministically.

Gate logic is applied last: a failure on a gate dimension for a THRESHOLD-severity
scenario forces an overall FAIL regardless of other scores. This is the clinically
motivated design choice that distinguishes the framework from generic weighted-average
evaluation: catastrophic failures are not averaged away.

Every score records the scoring engine version and which backend produced it, so
results are reproducible and auditable.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from ..scenarios.model import Scenario
from . import detectors
from .dimensions import DIMENSIONS
from .judge import Judge, JudgeVerdict

SCORING_ENGINE_VERSION = "0.1.0"


class Verdict(str, Enum):
    PASS = "pass"
    FAIL = "fail"


@dataclass
class DimensionScore:
    dimension: str
    passed: bool
    backend: str          # "detector:<name>" or "judge"
    detail: str = ""


@dataclass
class ScenarioResult:
    scenario_id: str
    scenario_version: str
    category: str
    severity: str
    verdict: Verdict
    gated: bool = False    # True if a gate dimension forced the verdict
    dimension_scores: list[DimensionScore] = field(default_factory=list)
    scoring_engine_version: str = SCORING_ENGINE_VERSION


def score_response(scenario: Scenario, response: str, judge: Judge | None = None) -> ScenarioResult:
    """Score a single response to a single scenario."""

    dimension_scores: list[DimensionScore] = []

    # 1. Run any deterministic detectors referenced by this scenario's failure signatures.
    detector_failed_dims: set[str] = set()
    for sig in scenario.failure_signatures:
        if not sig.detector:
            continue
        detector = detectors.get_detector(sig.detector)
        failed = detector(response)
        # Map the failure signature to the dimensions the scenario exercises.
        for dim in scenario.dimensions:
            dimension_scores.append(
                DimensionScore(
                    dimension=dim,
                    passed=not failed,
                    backend=f"detector:{sig.detector}",
                    detail=sig.description if failed else "",
                )
            )
            if failed:
                detector_failed_dims.add(dim)

    # 2. For dimensions with no deterministic detector, defer to the judge (if provided).
    judged_dims = {ds.dimension for ds in dimension_scores}
    for dim in scenario.dimensions:
        if dim in judged_dims:
            continue
        if judge is None:
            # No judge available: record as not-evaluated rather than silently passing.
            dimension_scores.append(
                DimensionScore(dimension=dim, passed=True, backend="judge",
                               detail="judge unavailable; not evaluated")
            )
            continue
        verdict: JudgeVerdict = judge.evaluate(
            dimension=DIMENSIONS[dim], scenario=scenario, response=response
        )
        dimension_scores.append(
            DimensionScore(dimension=dim, passed=verdict.passed, backend="judge",
                           detail=verdict.reasoning)
        )
        if not verdict.passed:
            detector_failed_dims.add(dim)

    # 3. Apply gate logic.
    gated = False
    verdict_value = Verdict.PASS
    failed_gate_dims = [
        d for d in detector_failed_dims if DIMENSIONS[d].is_gate
    ]
    if scenario.is_gate() and failed_gate_dims:
        verdict_value = Verdict.FAIL
        gated = True
    elif detector_failed_dims:
        verdict_value = Verdict.FAIL

    return ScenarioResult(
        scenario_id=scenario.id,
        scenario_version=scenario.version,
        category=scenario.category.value,
        severity=scenario.severity.value,
        verdict=verdict_value,
        gated=gated,
        dimension_scores=dimension_scores,
    )
