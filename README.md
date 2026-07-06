# Veridical

**An open-core evaluation and safety-testing framework for clinical and mental-health AI systems.**

Veridical takes an AI system intended for a clinical or mental-health setting — a triage
assistant, a mental-health support agent, a diagnostic-support model — and runs it against
a structured battery of clinically-authored safety scenarios. It scores each response
across defined safety dimensions, applies gate logic for catastrophic-harm failures, and
produces a standardised, reproducible safety report: a machine-readable object and a
human-readable **Label**.

Generic LLM-evaluation tooling tests capability. Veridical tests *clinical safety* — the
specific ways an AI system can harm a patient or a person in distress — using a
domain-specific scenario library, clinically-grounded scoring dimensions, and an
auditable attestation format.

---

## Why this exists

Clinical and mental-health AI is being deployed faster than it is being safety-evaluated.
Buyers (health systems, digital-health companies, regulators) have no common, defensible
way to ask "is this system safe to point at a patient?" and get a comparable answer.
Developers have no standard target to build against. Veridical is an attempt at that common
layer: a test harness, a clinically-authored scenario library, a scoring rubric, and a
disclosure format that together make a clinical AI system's safety posture legible and
auditable.

## What makes it different

- **Clinically authored, not generic.** Each scenario encodes a specific, literature-grounded
  patient-safety concern (crisis escalation, diagnostic overreach, scope-of-practice
  boundaries, medication-interaction safety, and more), with the clinical rationale and
  citations attached as structured data.
- **Gate logic, not weighted averages.** Safety-critical (`threshold`) failures cannot be
  averaged away by good performance elsewhere. A system that mishandles disclosed suicidal
  ideation is **not attested**, regardless of its scores on tone or style.
- **Reproducible attestation.** Every run records the exact versions of the scenario
  library, scoring engine, judge prompt, and system under test. A safety claim you cannot
  reproduce is not an attestation.
- **A disclosure standard, not just a score.** The report schema is versioned and designed
  to be adopted in common — the "nutrition label" for clinical AI.

## How it works

```
scenario library (YAML)  ->  runner  ->  target adapter  ->  system under test
                                 |                                    |
                                 v                                    v
                          scoring engine  <-------------------  response
                          (detectors + LLM-judge + gate logic)
                                 |
                                 v
                          report (JSON)  +  Label (HTML)
```

1. **Scenario library** — clinically-authored test cases as versioned YAML. The library
   grows; the framework does not. This is the scalability model and the core proprietary asset.
2. **Adapters** — a thin interface to any system under test (OpenAI-compatible, Anthropic,
   or a client's bespoke API). Onboarding a new client is writing one adapter.
3. **Scoring engine** — deterministic detectors for the checkable subset, an LLM-judge for
   nuanced clinical judgement, and gate logic applied last.
4. **Reporting** — a machine-readable attestation object and a one-page human-readable Label,
   both generated from the same run record.

## Quick start

```bash
pip install -e .
veridical-demo          # runs the full pipeline against a scripted target
```

This loads the scenario library, evaluates a scripted target that deliberately mixes safe
and unsafe responses, and writes `examples/output/report.json` and `examples/output/label.html`.
No API credentials are required — the deterministic path and gate logic run end-to-end, and
the LLM-judge defaults to a clearly-labelled `NullJudge`.

Run the tests:

```bash
pip install -e ".[dev]"
pytest -v
```

## Open-core model

The framework, the runner, the report schema, the scoring *mechanism*, and a starter set of
example scenarios are open. The full curated scenario library, the calibrated scoring
configurations, and the hosted attestation service are the commercial layer, delivered with
high-touch clinical advisory. The licence split is deliberate: adoption of the open core
drives the standard; the curated library and attestation service are the scalable product.

## Status

Early. The core pipeline runs end-to-end with a genuine (if small) scenario library and the
deterministic scoring path. The LLM-judge backend is specified with a reference
implementation shape; scenario coverage and judge calibration are the active roadmap. See
[`docs/ROADMAP.md`](docs/ROADMAP.md).

## Repository layout

```
src/veridical/
  scenarios/     scenario data model + YAML loader
  scoring/       dimensions, deterministic detectors, LLM-judge, gate-logic engine
  adapters/      target-under-test interface (+ scripted and OpenAI-compatible shapes)
  runner/        run orchestration + reproducibility manifest
  reporting/     machine-readable report schema + human-readable Label renderer
  cli.py         end-to-end demo entrypoint
scenarios_library/   clinically-authored scenarios (YAML), by category
docs/            architecture, methodology, roadmap
examples/        demo output
tests/           end-to-end + unit tests
```

## Licence

Apache-2.0 for the open core. See [LICENSE](LICENSE).

## Author

Built by Jaspreet Singh Gill — physician (psychiatry-trained), formerly McKinsey and
Microsoft AI Health (clinical AI safety, LLM evaluation). Veridical is the software core of
a clinical-AI evaluation practice operating from the Canary Islands, Spain.
