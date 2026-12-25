"""python3 -m broadcast.mapping {map,validate,status,review,promote} --root . --date YYYY-MM-DD"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .mapper import ReviewError, map_day, promote, review, status, validate_candidates


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-mapping", description="PREREG-001 M2: deltas -> candidate ledger events (review queue)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("map", "validate", "status", "promote", "review"):
        p = sub.add_parser(name)
        p.add_argument("--root", type=Path, default=Path("."))
        p.add_argument("--date", required=True)
        if name == "review":
            p.add_argument("candidate_id")
            p.add_argument("--decision", required=True, choices=["accept", "reject"])
            p.add_argument("--reviewer", required=True)
            p.add_argument("--note", default="")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "map":
            doc = map_day(a.root, a.date)
            print(json.dumps({"watch_date": a.date, "counts": doc["counts"], "unmapped": doc["unmapped"],
                              "payload_sha256": doc["payload_sha256"]}, indent=2))
            errs = validate_candidates(a.root, a.date)
            print(json.dumps({"valid": not errs, "errors": errs}, indent=2))
            return 0 if not errs else 1
        if a.cmd == "validate":
            errs = validate_candidates(a.root, a.date)
            print(json.dumps({"valid": not errs, "errors": errs}, indent=2))
            return 0 if not errs else 1
        if a.cmd == "status":
            print(json.dumps(status(a.root, a.date), indent=2))
            return 0
        if a.cmd == "review":
            print(json.dumps(review(a.root, a.date, a.candidate_id, a.decision, a.reviewer, a.note), indent=2))
            return 0
        if a.cmd == "promote":
            print(json.dumps({"promoted": promote(a.root, a.date)}, indent=2))
            return 0
    except (ReviewError, FileNotFoundError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    return 1


if __name__ == "__main__":
    sys.exit(main())
