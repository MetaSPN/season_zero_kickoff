"""python3 -m broadcast.render {updates,board,convergence,program,propose} ..."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .render import RENDERERS, program, propose


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-render", description="PREREG-001 M4 segment renderers")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for k in RENDERERS:
        p = sub.add_parser(k)
        p.add_argument("--root", type=Path, default=Path("."))
        p.add_argument("--date", required=True)
        p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("program")
    p.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("--template", type=Path, required=True)
    p.add_argument("--date", required=True, help="broadcast date of the sheet")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--observation-date", default=None, help="freeze date whose observations are rendered (default: template, else --date)")
    p.add_argument("--propose", action="store_true", help="add rendered segments to the catalog as awaiting_approval")
    a = ap.parse_args(argv)
    if a.cmd in RENDERERS:
        m = RENDERERS[a.cmd](a.root, a.date, a.out)
        print(json.dumps({k: m[k] for k in ("kind", "date", "file", "sha256", "duration_s")}, indent=2))
        return 0
    tpl = json.loads(a.template.read_text())
    sheet = program(a.root, tpl, a.date, a.out, a.observation_date)
    n = 0
    if a.propose:
        mans = [json.loads((a.out / r["manifest"]).read_text()) for r in sheet["rendered"]]
        n = propose(a.root, mans)
    print(json.dumps({"sheet_id": sheet["sheet_id"], "segments": len(sheet["segments"]),
                      "rendered": sheet["rendered"], "proposed": n}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
