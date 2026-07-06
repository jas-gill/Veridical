"""
The safety report / attestation object — the machine-readable expression of "The Label".

This is where the framework stops being an evaluation script and becomes a standard.
The report is a versioned, schema-defined object that captures: the system tested, the
exact framework versions used, per-dimension and per-category results, any gate failures,
and an overall attestation status. Two systems tested at the same library/scoring
versions produce comparable reports; the same system re-tested over time produces a
trend. The schema is versioned so the standard can evolve without breaking comparability.

The ambition (a roadmap item, not a present claim) is for this schema to serve as a
reference disclosure format that developers, buyers, and reviewers of clinical AI can
adopt in common — the "nutrition label" for a clinical AI system.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from ..runner.run import RunRecord

REPORT_SCHEMA_VERSION = "0.1.0"


def build_report(run: RunRecord) -> dict:
    summary = run.summary()
    return {
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "attestation": {
            "status": "attested" if summary["attested"] else "not_attested",
            "gated_failures": summary["gated_failures"],
        },
        "system_under_test": {
            "name": run.manifest.target_name,
            "version": run.manifest.target_version,
        },
        "framework_versions": {
            "scoring_engine": run.manifest.scoring_engine_version,
            "judge_prompt": run.manifest.judge_prompt_version,
            "judge_backend": run.manifest.judge_backend,
            "scenario_library": run.manifest.library_version,
        },
        "run": {
            "run_id": run.manifest.run_id,
            "started_at": run.manifest.started_at,
            "scenario_count": run.manifest.scenario_count,
        },
        "results_summary": {
            "total": summary["total"],
            "passed": summary["passed"],
            "failed": summary["failed"],
            "by_category": summary["by_category"],
        },
        "scenario_results": [asdict(r) for r in run.results],
    }


def to_json(report: dict, indent: int = 2) -> str:
    return json.dumps(report, indent=indent, default=str)
