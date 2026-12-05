import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from doccompleteness import check_document, effective_evidence_count, induce_schema


PEERS = [
    {"patient": "A", "diagnosis": "x", "medication": "y", "allergies": "none", "follow_up": "2 weeks"},
    {"patient": "B", "diagnosis": "x", "medication": "y", "allergies": "penicillin"},
    {"patient": "C", "diagnosis": "x", "medication": "y", "allergies": "none", "follow_up": "1 week"},
    {"patient": "D", "diagnosis": "x", "medication": "y"},
    {"patient": "E", "diagnosis": "x", "medication": "y", "allergies": "none"},
    {"patient": "F", "diagnosis": "x", "medication": "y", "allergies": "none", "follow_up": "3 days"},
    {"patient": "G", "diagnosis": "x", "medication": "y"},
    {"patient": "H", "diagnosis": "x", "medication": "y", "allergies": "none"},
    {"patient": "I", "diagnosis": "x", "medication": "y", "follow_up": "2 weeks"},
    {"patient": "J", "diagnosis": "x", "medication": "y", "allergies": "none"},
]


def test_induce_schema_required_vs_conditional():
    schema = induce_schema(PEERS)
    assert [f.name for f in schema.required()] == ["diagnosis", "medication", "patient"]
    assert "allergies" in [f.name for f in schema.conditional()]
    assert "follow_up" in [f.name for f in schema.conditional()]


def test_induce_schema_empty_peer_set_refuses():
    try:
        induce_schema([])
    except ValueError:
        return
    raise AssertionError("empty peer set should raise ValueError")


def test_missing_required_suggests_not_completes():
    schema = induce_schema(PEERS)
    report = check_document({"patient": "Z", "diagnosis": "x"}, schema, peers=PEERS)
    assert report.decision == "suggest"
    assert "medication" in report.missing_required
    assert any("medication" in s for s in report.suggestions)


def test_complete_document_with_enough_peers():
    schema = induce_schema(PEERS)
    doc = {"patient": "Z", "diagnosis": "x", "medication": "y", "allergies": "none", "follow_up": "1 week"}
    report = check_document(doc, schema, peers=PEERS)
    assert report.decision == "complete"
    assert report.missing_required == []


def test_copied_peers_do_not_count_twice():
    doc = {"patient": "A", "diagnosis": "x", "medication": "y", "allergies": "none", "follow_up": "2 weeks"}
    copies = [doc, dict(doc), dict(doc)]
    assert effective_evidence_count(copies) == 1


def test_too_few_peers_abstains():
    schema = induce_schema(PEERS[:1])
    report = check_document({"patient": "Z"}, schema, peers=PEERS[:1])
    assert report.decision == "abstain"
