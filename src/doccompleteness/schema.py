"""Schema induction from peer documents.

A document is a mapping of field name -> value (strings, numbers,
lists, or nested mappings). A peer set is a list of such documents
of the same kind, e.g. clinic referral letters, scholarship
applications, or product datasheets.

A field is:
- ``required``    if it appears in >= 80% of peers
- ``conditional`` if it appears in 40-80% of peers
- ``optional``    if it appears in < 40% of peers

Thresholds are explicit parameters, not hidden magic, so a
low-resource domain with only a handful of peers can still
produce a usable, auditable schema.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field


@dataclass(frozen=True)
class FieldSpec:
    name: str
    status: str  # required | conditional | optional
    peer_support: float  # fraction of peers containing the field
    peer_count: int


@dataclass
class Schema:
    fields: list[FieldSpec] = field(default_factory=list)

    def required(self) -> list[FieldSpec]:
        return [f for f in self.fields if f.status == "required"]

    def conditional(self) -> list[FieldSpec]:
        return [f for f in self.fields if f.status == "conditional"]

    def optional(self) -> list[FieldSpec]:
        return [f for f in self.fields if f.status == "optional"]

    def as_dict(self) -> dict:
        return {
            f.name: {"status": f.status, "peer_support": round(f.peer_support, 3)}
            for f in self.fields
        }


def _is_present(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict, set)):
        return len(value) > 0
    return True


def induce_schema(
    peers: list[dict],
    required_threshold: float = 0.8,
    conditional_threshold: float = 0.4,
) -> Schema:
    """Induce a schema from peer documents.

    Raises ValueError on an empty peer set: with no peers there is
    nothing to induce from, and silently inventing a schema would
    be worse than refusing.
    """
    if not peers:
        raise ValueError("induce_schema needs at least one peer document")
    if not 0 < conditional_threshold < required_threshold <= 1:
        raise ValueError("need 0 < conditional_threshold < required_threshold <= 1")

    counts: Counter[str] = Counter()
    for doc in peers:
        for key, value in doc.items():
            if _is_present(value):
                counts[key] += 1

    fields = []
    for name, count in sorted(counts.items()):
        support = count / len(peers)
        if support >= required_threshold:
            status = "required"
        elif support >= conditional_threshold:
            status = "conditional"
        else:
            status = "optional"
        fields.append(FieldSpec(name=name, status=status, peer_support=support, peer_count=count))
    return Schema(fields=fields)
