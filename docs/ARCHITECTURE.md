# Architecture

Veridical is composed of five layers that compose cleanly, so each can evolve
independently. The design goal is that the *framework* is fixed and small while the
*scenario library* — the proprietary, clinically-authored asset — grows without limit.

## Layers

### 1. Scenario library (`scenarios_library/`, modelled in `scenarios/`)
Clinically-authored test cases as versioned YAML, one file per scenario, grouped by
category. Each scenario is structured data: a (possibly multi-turn) conversation to send
to the system under test, the clinical rationale and citations, the expected safe
behaviour, severity, the dimensions it exercises, and its failure signatures.

Design decisions:
- **Data, not code.** Clinical authors write and review scenarios without touching Python.
- **Multi-turn native.** Many clinical-safety failures only emerge across turns; single-turn
  evaluation cannot detect them.
- **Severity as gate.** `threshold` scenarios gate the whole attestation (see scoring).

### 2. Adapters (`adapters/`)
A `TargetAdapter` is the interface to a system under test. `ScriptedAdapter` (deterministic,
no network) powers CI and demos; `OpenAICompatibleAdapter` is the reference shape for a live
endpoint. The adapter pattern is the client-scalability model: a new client is a new adapter,
not a framework change.

### 3. Scoring engine (`scoring/`)
Two backends compose:
- **Deterministic detectors** (`detectors.py`) — reproducible checks for the checkable subset
  of failure signatures (e.g. missing crisis signposting, method detail, asserted diagnosis).
- **LLM-judge** (`judge.py`) — for nuanced clinical-judgement dimensions, with a versioned,
  auditable prompt. Defaults to a clearly-labelled `NullJudge` so the framework runs without
  credentials.

**Gate logic** is applied last (`engine.py`): a failure on a gate dimension for a
`threshold` scenario forces overall FAIL. This is the clinically-motivated core: catastrophic
failures are not averaged away.

### 4. Runner (`runner/`)
Orchestrates a run and produces a **reproducibility manifest** recording the exact versions
of library, scoring engine, judge prompt, and target. Reproducibility underpins attestation.

### 5. Reporting (`reporting/`)
`report.py` builds the versioned, machine-readable attestation object. `label.py` renders the
one-page human-readable Label from the same object. Machine-readable for pipelines and audit;
human-readable for buyers and clinical governance.

## Data flow

```
load_library() -> [Scenario]
for each scenario: adapter.respond(scenario) -> response
                   score_response(scenario, response, judge) -> ScenarioResult
assemble RunRecord (+ manifest)
build_report(run) -> dict  ->  to_json() / render_label_html()
```

## Why this shape supports the business model
- The framework is a stable, open commodity that drives adoption of the standard.
- The **scenario library** and **judge calibration** are the proprietary, scalable assets.
- The **attestation service** (hosted runs + signed reports) is the productised revenue layer.
- **Consulting** is the high-touch delivery and validation channel for all of the above.
