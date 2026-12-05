"""Peer-augmented, evidence-calibrated document completeness.

Detect missing information in documents in low-resource domains:
induce the expected schema from peer documents, check source
independence before counting evidence, and decide
Complete / Suggest / Abstain under uncertainty.

Research basis: Md Rakibul Hasan's doctoral proposal
"Peer-Augmented, Evidence-Calibrated Document Completeness"
(Tottori University, supervisor Prof. Masaki Murata), building on
Murata's CICLing 2018 work on inadequate descriptions in Wikipedia.
"""

from .checker import CompletenessReport, check_document
from .independence import effective_evidence_count, shingles
from .schema import FieldSpec, Schema, induce_schema

__all__ = [
    "CompletenessReport",
    "FieldSpec",
    "Schema",
    "check_document",
    "effective_evidence_count",
    "induce_schema",
    "shingles",
]

__version__ = "0.1.0"
