"""Source-independence checking before counting evidence.

Copied pages are not independent evidence. Two peer documents
that are near-duplicates (high Jaccard similarity over word
shingles) are clustered together and count as one source.

This is deliberately simple and explainable: a low-resource
domain cannot afford a black-box deduplicator, and a human
reviewer must be able to see *why* two sources were merged.
"""
from __future__ import annotations

import re

_WORD = re.compile(r"[a-z0-9]+")


def _words(text: str) -> list[str]:
    return _WORD.findall(text.lower())


def shingles(text: str, k: int = 5) -> set[str]:
    """Word k-shingles of a text (empty set for very short texts)."""
    words = _words(text)
    if len(words) < k:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i : i + k]) for i in range(len(words) - k + 1)}


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _flatten(doc: dict) -> str:
    parts = []
    for key, value in sorted(doc.items()):
        if isinstance(value, dict):
            parts.append(f"{key}: {_flatten(value)}")
        elif isinstance(value, list):
            parts.append(f"{key}: {' '.join(str(v) for v in value)}")
        else:
            parts.append(f"{key}: {value}")
    return " ".join(parts)


def cluster_duplicates(docs: list[dict], threshold: float = 0.8) -> list[list[int]]:
    """Group near-duplicate documents. Returns clusters of indices.

    Greedy single-link clustering: a document joins the first
    cluster whose representative it resembles at >= threshold.
    """
    clusters: list[list[int]] = []
    reps: list[set] = []
    for i, doc in enumerate(docs):
        sig = shingles(_flatten(doc))
        placed = False
        for c, rep in enumerate(reps):
            if jaccard(sig, rep) >= threshold:
                clusters[c].append(i)
                placed = True
                break
        if not placed:
            clusters.append([i])
            reps.append(sig)
    return clusters


def effective_evidence_count(docs: list[dict], threshold: float = 0.8) -> int:
    """How many *independent* sources are in ``docs``."""
    return len(cluster_duplicates(docs, threshold=threshold))
