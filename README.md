# A Trustworthy Assistant of document-completeness

**Peer-augmented, evidence-calibrated document completeness — detect missing information in low-resource domains.**

A short document can look complete and still be missing the one field a decision depends on. This library checks a document against the schema *induced from its peers*, checks that the evidence behind that schema is actually independent, and then decides — explicitly — whether to say **Complete**, **Suggest**, or **Abstain**.

> **Status: early, honest v0.1.0.** This is a new research prototype, not an established ecosystem library. It has no dependents, no download counts, and no external contributors yet. It is published openly so the method can be inspected, reproduced, and improved — not to claim adoption it does not have.

## Why this exists

In low-resource domains there is no large labelled dataset and no fixed form to check against. What exists is a handful of peer documents of the same kind — referral letters, scholarship applications, datasheets, incident reports. The method in this repo:

1. **Induce the schema from peers.** A field present in ≥80% of peers is *required*, 40–80% is *conditional*, below that *optional*. Thresholds are parameters, not hidden magic.
2. **Check source independence before counting evidence.** Copied pages are not independent evidence. Near-duplicate peers (Jaccard similarity over word shingles) are clustered and count as one source.
3. **Decide under uncertainty.** `complete` only with no required field missing and confidence ≥ 0.8. `suggest` lists exactly what is missing. `abstain` refuses to judge when there are too few independent peers — instead of guessing.

## Research basis

This implements the first year ("Detect") of my doctoral proposal:

> **Peer-Augmented, Evidence-Calibrated Document Completeness: Detecting Missing Information, Supporting Completion, and Enabling Trustworthy Decisions in Low-Resource Domains** — direct doctoral applicant, Tottori University, supervisor Prof. Masaki Murata (April 2027 admission; eligibility screening passed Oct 2026; interview 7 Dec 2026).

It builds on Prof. Murata's CICLing 2018 work on inadequate descriptions in Wikipedia. My earlier publications are in NLP/ML:

- *Technologies* 2023 (MDPI) — https://doi.org/10.3390/technologies11010024
- IEEE IC4ME2 2019 — https://ieeexplore.ieee.org/document/9036670

## Quick start

```bash
pip install -e .
python -m doccompleteness --peers examples/peers.json --document examples/document.json --pretty
```

Or as a library:

```python
from doccompleteness import induce_schema, check_document

peers = [
    {"patient": "A", "diagnosis": "x", "medication": "y", "allergies": "none"},
    {"patient": "B", "diagnosis": "x", "medication": "y", "allergies": "penicillin"},
    # ... more peers of the same kind
]
schema = induce_schema(peers)          # required / conditional / optional
report = check_document({"patient": "Z", "diagnosis": "x"}, schema, peers=peers)
print(report.as_dict())
# {'decision': 'suggest', 'confidence': 0.72, 'missing_required': ['medication'], ...}
```

Run the tests:

```bash
python -m pytest tests -q
```

## What it is not (yet)

- Not a medical, legal, or safety-critical checker. The example peers are synthetic referral-style records, not real patient data.
- Not a schema for every document kind — a new kind needs its own peer set.
- No retrieval or completion generation yet (Years 2–3 of the proposal: Retrieve & Support, then Decide).

## Roadmap

- **v0.2** — multilingual text handling (Bangla / Japanese peer documents), better conditional-field rules.
- **v0.3** — retrieval: suggest *where* the missing field can be found in linked sources, with source-independence kept.
- **v0.4** — a small evaluation set with human-judged completeness, so confidence can be calibrated against real judgements instead of peer frequency alone.

## How I would use Claude for this project

If I receive Claude access through the Claude for Open Source program, I would use it specifically for this repository, for 6 months:

1. **Code review and refactoring** of the checker, independence clustering, and CLI — keeping the decision rule auditable, not buried in a model call.
2. **Test generation** — adversarial peer sets (copied documents, contradictory fields, near-empty documents) to find where the Complete/Suggest/Abstain boundaries break.
3. **Documentation** — worked examples in low-resource domains, and a CONTRIBUTING guide so external contributors can add a peer set for a new document kind without touching the core.
4. **Evaluation design** — a human-judged completeness benchmark, and the analysis code for it.

I would *not* use it to invent adoption, users, or results. The code, tests, and evaluation will stay public in this repository either way.

## Contributing

Issues and pull requests are welcome. The one rule: never silently invent a schema, a field, or evidence. If the peers do not support a judgement, the correct answer is `abstain` — and the code should say why.

## License

MIT. Author: Md Rakibul Hasan (https://github.com/Rakib-Hasan031).
