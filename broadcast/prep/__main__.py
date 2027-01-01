"""python3 -m broadcast.prep {start,approve,status} --date YYYY-MM-DD ..."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .prep import _load, approve, start


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-prep", description="PREREG-001 M6: one-command prep, timed (A3)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "approve", "status"):
        p = sub.add_parser(name)
        p.add_argument("--root", type=Path, default=Path("."))
        p.add_argument("--date", required=True, help="broadcast date")
        if name != "status":
            p.add_argument("--at", default=None, help="ISO time with zone of Leo's own action (default: now, ET)")
        if name == "start":
            p.add_argument("--observation-date", default=None)
            p.add_argument("--template", type=Path, default=None)
        if name == "approve":
            p.add_argument("--by", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "start":
            r = start(a.root, a.date, a.observation_date, a.at, a.template)
            print(json.dumps({"review": r["review"], "sheet_id": r["sheet"]["sheet_id"], "started_at": r["prep"]["started_at"],
                              "errors_before_approval": r["validation"]["errors"]}, indent=2))
        elif a.cmd == "approve":
            r = approve(a.root, a.date, a.by, a.at)
            print(json.dumps(r["prep"], indent=2))
        else:
            print(json.dumps(_load(a.root, a.date), indent=2))
    except (RuntimeError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
