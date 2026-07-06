# Contributing

Veridical separates the open framework from the proprietary curated library.

## Contributions welcome on the open core
- Framework code (scenarios model, scoring engine, adapters, runner, reporting)
- Deterministic detectors
- Reference adapters for new target types
- Documentation and tests

## Scenario contributions
Example/starter scenarios are welcome under `scenarios_library/`. Every scenario must
include a clinical rationale and, where possible, citations. Scenarios touching
safety-critical categories are reviewed for clinical soundness before merge. The full
curated clinical library is maintained separately as the commercial layer.

## Standards
- All PRs must pass CI (`veridical-demo` + `pytest`).
- New scoring behaviour must be covered by tests.
- Keep the judge auditable: any judge prompt change bumps `JUDGE_PROMPT_VERSION`.
