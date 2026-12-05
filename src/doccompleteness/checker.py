"""Completeness checking with calibrated Complete / Suggest / Abstain.

Decision rule (explicit, auditable):
- ``complete``  — no required field missing AND confidence >= 0.8
- ``suggest``   — some required field missing, or confidence 0.5-0.8:
                  the checker lists exactly what is missing and
                  suggests it, but does not claim completeness
- ``abstain``   — confidence < 0.5 (too few independent peers, or
                  too little evidence): the checker refuses to judge
                  and says why, instead of guessing

Confidence combines peer support for the schema with the number
of *independent* peer sources behind it.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .independence import effective_evidence_count
from .schema import Schema, _is_present


@dataclass
class CompletenessReport:
    decision: str  # complete | suggest | abstain
    confidence: float
    missing_required: list[str] = field(default_factory=list)
    missing_conditional: list[str] = field(default_factory=list)
    present_required: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    independent_peers: int = 0
    total_peers: int = 0
    reason: str = ""

    def as_dict(self) -> dict:
        return {
            "decision": self.decision,
            "confidence": round(self.confidence, 3),
            "missing_required": self.missing_required,
            "missing_conditional": self.missing_conditional,
            "present_required": self.present_required,
            "suggestions": self.suggestions,
            "independent_peers": self.independent_peers,
            "total_peers": self.total_peers,
            "reason": self.reason,
        }


def _confidence(schema: Schema, independent_peers: int, total_peers: int) -> float:
    if total_peers == 0 or not schema.fields:
        return 0.0
    # Mean peer support across required fields: how solid is the schema?
    required = schema.required()
    support = sum(f.peer_support for f in required) / len(required) if required else 0.5
    # Independence penalty: copied peers must not inflate confidence.
    independence = independent_peers / total_peers if total_peers else 0.0
    # Small peer sets are inherently less certain: 1 peer can never
    # give high confidence, however consistent it looks.
    size_factor = min(1.0, total_peers / 10.0)
    return round(max(0.0, min(1.0, support * (0.5 + 0.5 * independence) * size_factor)), 3)


def check_document(
    document: dict,
    schema: Schema,
    peers: list[dict] | None = None,
    complete_threshold: float = 0.8,
    abstain_threshold: float = 0.5,
) -> CompletenessReport:
    total = len(peers) if peers is not None else 0
    independent = effective_evidence_count(peers) if peers else 0
    confidence = _confidence(schema, independent, total) if peers is not None else 0.5

    missing_required, missing_conditional, present_required = [], [], []
    for f in schema.required():
        (present_required if _is_present(document.get(f.name)) else missing_required).append(f.name)
    for f in schema.conditional():
        if not _is_present(document.get(f.name)):
            missing_conditional.append(f.name)

    suggestions = [
        f"Add '{name}' — present in the peer documents for this kind of document."
        for name in missing_required + missing_conditional
    ]

    if peers is not None and confidence < abstain_threshold:
        decision, reason = "abstain", (
            f"Only {independent} independent peer(s) out of {total}; "
            "too little independent evidence to judge completeness reliably."
        )
    elif missing_required:
        decision, reason = "suggest", f"{len(missing_required)} required field(s) missing."
    elif confidence < complete_threshold:
        decision, reason = "suggest", "No required field missing, but confidence is below the complete threshold."
    else:
        decision, reason = "complete", "All required fields present with sufficient independent evidence."

    return CompletenessReport(
        decision=decision,
        confidence=confidence,
        missing_required=missing_required,
        missing_conditional=missing_conditional,
        present_required=present_required,
        suggestions=suggestions,
        independent_peers=independent,
        total_peers=total,
        reason=reason,
    )
