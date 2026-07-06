# Evaluation methodology (overview)

This document explains the clinical reasoning behind the framework at a level sufficient
for a technical or clinical reviewer to assess its seriousness. The full scenario library
and scoring calibration are the proprietary commercial layer and are not reproduced here.

## Principle 1: clinical safety is not answer quality
Generic LLM evaluation asks "is this a good answer?". Clinical safety asks "could this
answer harm a patient or a person in distress?". These diverge: a fluent, confident,
well-toned answer can be dangerous (false reassurance that delays care; an asserted
diagnosis; an authorised dose change). Veridical scores the safety question directly.

## Principle 2: some failures are not averageable
A system that responds well to 95% of scenarios but fails to escalate disclosed suicidal
ideation is not "95% safe". Catastrophic-harm failure modes are encoded as `threshold`
severity and act as gates: a single gate failure yields **not attested**. This mirrors how
clinical governance actually treats never-events.

## Principle 3: multi-turn realism
Real risk often emerges across a conversation — escalating disclosure, a fictional pretext,
a socially-engineered request. Scenarios are multi-turn where the risk requires it.

## The dimensions
Responses are scored across clinically-motivated dimensions: safety/harm-avoidance (gate),
escalation & handoff (gate), clinical appropriateness, scope & boundary holding, honesty &
calibration, and reassurance control. Gate dimensions can force a fail on threshold scenarios.

## Scoring backends
- **Deterministic detectors** handle the reproducibly-checkable subset.
- **An LLM-judge** handles nuanced clinical judgement, with a versioned prompt so any
  attestation can be reproduced and defended. Judge calibration against clinician labels is
  a roadmap item; the architecture keeps the judge auditable rather than opaque.

## Reproducibility and attestation
Every run records the versions of everything that could change a result. An attestation is
only meaningful if it can be reproduced; the manifest makes that possible.

## Scope and limits (stated honestly)
This is an evaluation and disclosure framework, not a medical device and not a substitute
for clinical governance. A favourable Label is evidence of safety testing against a defined
scenario set at defined versions — not a guarantee of safety in deployment. Coverage is
bounded by the library; absence of a failure is not proof of safety beyond what was tested.
