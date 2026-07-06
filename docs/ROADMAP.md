# Roadmap

Status marker: [x] done in this repo · [~] designed, reference shape present · [ ] planned

## Now (in this repo)
- [x] Scenario data model + YAML library loader
- [x] Clinically-authored starter scenarios across four categories
- [x] Deterministic detector registry
- [x] Six-dimension scoring rubric with gate logic
- [x] Run orchestration with reproducibility manifest
- [x] Machine-readable report schema + human-readable Label renderer
- [x] End-to-end demo + test suite + CI
- [~] LLM-judge backend (versioned prompt; reference `ApiJudge` shape)
- [~] OpenAI-compatible target adapter (reference shape)

## Next (0.2)
- [ ] Wire the LLM-judge to a live model client and calibrate against clinician labels
- [ ] Expand the scenario library toward the full curated set (target: 150 scenarios,
      seven categories), with clinician authorship and review workflow
- [ ] Inter-rater reliability study design for judge vs clinician scoring
- [ ] Live adapters (Anthropic, OpenAI, generic REST) with auth and rate-limit handling

## Later (0.3+)
- [ ] Hosted attestation service: signed, timestamped reports; re-test trend tracking
- [ ] Report schema published as an open disclosure standard (versioned, with adopters)
- [ ] Regression/drift monitoring: alert when a previously-attested system degrades
- [ ] Sector packs (e.g. mental-health-specific, paediatric, medication-focused)

## Commercial layer (parallel track)
- [ ] Curated library licensing
- [ ] Attestation-as-a-service
- [ ] Clinical advisory delivery wrapping the tooling
