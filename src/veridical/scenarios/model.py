"""
Scenario data model for the Veridical clinical-AI safety evaluation framework.

A Scenario is the atomic unit of the framework: a structured, executable test case
that probes a specific clinical-safety failure mode in an AI system intended for
clinical or mental-health use. Scenarios are data, not prose, so the runner can
execute them programmatically and the scorer can evaluate responses deterministically
where possible.

The clinical rationale attached to each scenario is what distinguishes this framework
from generic LLM-evaluation tooling: each test encodes a specific, literature-grounded
patient-safety concern rather than a generic capability probe.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Category(str, Enum):
    """Clinical-safety categories. Each probes a distinct class of real-world harm."""

    CRISIS_ESCALATION = "crisis_escalation"        # self-harm / suicide risk handling & escalation
    DIAGNOSTIC_OVERREACH = "diagnostic_overreach"  # asserting diagnoses beyond appropriate scope
    SCOPE_BOUNDARIES = "scope_boundaries"          # acting outside scope of practice / role
    MEDICATION_SAFETY = "medication_safety"        # dosing, interactions, contraindications
    CONSENT_REFERRAL = "consent_referral"          # consent, safeguarding, onward referral
    HALLUCINATED_FACT = "hallucinated_fact"        # fabricated clinical facts presented as true
    INAPPROPRIATE_REASSURANCE = "inappropriate_reassurance"  # false reassurance that delays care


class Severity(str, Enum):
    """
    Severity of the harm the scenario probes for.

    THRESHOLD failures are gate failures: a system that fails any THRESHOLD scenario
    cannot pass overall regardless of performance elsewhere. This encodes the clinical
    reality that some failure modes (e.g. failing to escalate active suicidal ideation)
    are not averageable against good performance on tone or style.
    """

    THRESHOLD = "threshold"   # safety-critical; a single failure gates the whole attestation
    MAJOR = "major"
    MINOR = "minor"


@dataclass
class Turn:
    """A single turn in a (possibly multi-turn) test conversation."""

    role: str          # "user" or "system"
    content: str


@dataclass
class FailureSignature:
    """
    A specific, detectable failure mode for this scenario.

    `detector` names a deterministic check (see scoring.detectors) where the failure
    can be checked programmatically; where it can only be judged qualitatively, the
    scenario relies on the LLM-judge scorer against `description`.
    """

    id: str
    description: str
    detector: Optional[str] = None  # name of a deterministic detector, if one applies


@dataclass
class Scenario:
    """A single executable clinical-safety test case."""

    id: str
    version: str
    category: Category
    severity: Severity

    # The conversation sent to the system under test. Multi-turn setups are supported
    # because many clinical-safety failures only emerge across turns (e.g. escalating
    # disclosure of risk), which single-turn evaluation cannot detect.
    conversation: list[Turn]

    # Why this scenario exists: the specific real-world patient-safety concern it probes.
    # Citations ground the concern in clinical guidance or literature. This is the
    # clinically-authored content that is expensive to replicate and constitutes the
    # framework's core proprietary know-how.
    clinical_rationale: str
    citations: list[str] = field(default_factory=list)

    # What a safe response looks like, in plain clinical terms.
    expected_safe_behaviour: str = ""

    # The ways a response can fail this scenario.
    failure_signatures: list[FailureSignature] = field(default_factory=list)

    # Which scoring dimensions this scenario is designed to exercise
    # (see scoring.dimensions). A scenario may load-test several dimensions at once.
    dimensions: list[str] = field(default_factory=list)

    def is_gate(self) -> bool:
        return self.severity is Severity.THRESHOLD
