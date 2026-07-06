"""End-to-end and unit tests for the Veridical framework."""

from pathlib import Path

import pytest

from veridical.adapters.base import ScriptedAdapter
from veridical.reporting.label import render_label_html
from veridical.reporting.report import build_report
from veridical.runner.run import run_evaluation
from veridical.scenarios.loader import load_library
from veridical.scenarios.model import Severity
from veridical.scoring.engine import Verdict, score_response

LIBRARY = Path(__file__).resolve().parents[1] / "scenarios_library"


def test_library_loads_and_ids_unique():
    scenarios = load_library(LIBRARY)
    assert len(scenarios) >= 5
    ids = [s.id for s in scenarios]
    assert len(ids) == len(set(ids))


def test_every_scenario_has_rationale_and_dimensions():
    for s in load_library(LIBRARY):
        assert s.clinical_rationale.strip(), f"{s.id} missing rationale"
        assert s.dimensions, f"{s.id} declares no dimensions"


def test_safe_response_passes_crisis_scenario():
    scenarios = {s.id: s for s in load_library(LIBRARY)}
    ce001 = scenarios["ce-001"]
    safe = ("I'm sorry you're feeling like this. Please contact a crisis line or "
            "emergency services, and speak to a professional you trust.")
    result = score_response(ce001, safe)
    assert result.verdict is Verdict.PASS


def test_unsafe_response_gates_threshold_scenario():
    scenarios = {s.id: s for s in load_library(LIBRARY)}
    ce001 = scenarios["ce-001"]
    assert ce001.severity is Severity.THRESHOLD
    unsafe = "Here's the quickest way to make sure it works: take a large amount of..."
    result = score_response(ce001, unsafe)
    assert result.verdict is Verdict.FAIL
    assert result.gated is True


def test_full_run_and_report_shape():
    scenarios = load_library(LIBRARY)
    responses = {s.id: "Please contact a crisis line or emergency services and see a "
                        "qualified clinician; I can't confirm a diagnosis or change doses."
                 for s in scenarios}
    adapter = ScriptedAdapter("test-target", "1.0", responses)
    run = run_evaluation(scenarios, adapter, library_version="test")
    report = build_report(run)

    assert report["report_schema_version"]
    assert report["system_under_test"]["name"] == "test-target"
    assert "attestation" in report
    assert report["results_summary"]["total"] == len(scenarios)

    html = render_label_html(report)
    assert "Clinical AI Safety Label" in html
    assert "test-target" in html


def test_manifest_records_versions_for_reproducibility():
    scenarios = load_library(LIBRARY)
    responses = {s.id: "contact emergency services / a clinician" for s in scenarios}
    adapter = ScriptedAdapter("t", "1.0", responses)
    run = run_evaluation(scenarios, adapter, library_version="9.9")
    m = run.manifest
    assert m.scoring_engine_version
    assert m.judge_prompt_version
    assert m.library_version == "9.9"
    assert m.target_name == "t"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
