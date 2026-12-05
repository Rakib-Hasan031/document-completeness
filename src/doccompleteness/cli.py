"""CLI: python -m doccompleteness --peers peers.json --document doc.json"""
from __future__ import annotations

import argparse
import json
import sys

from .checker import check_document
from .schema import induce_schema


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Check a document for missing information, using peer documents as the schema.")
    p.add_argument("--peers", required=True, help="JSON file: list of peer documents (objects)")
    p.add_argument("--document", required=True, help="JSON file: the document to check (object)")
    p.add_argument("--pretty", action="store_true", help="Pretty-print the JSON report")
    args = p.parse_args(argv)

    with open(args.peers, encoding="utf-8") as fh:
        peers = json.load(fh)
    with open(args.document, encoding="utf-8") as fh:
        document = json.load(fh)

    schema = induce_schema(peers)
    report = check_document(document, schema, peers=peers)
    print(json.dumps(report.as_dict(), indent=2 if args.pretty else None, ensure_ascii=False))
    return 0 if report.decision != "abstain" else 2


if __name__ == "__main__":
    sys.exit(main())
