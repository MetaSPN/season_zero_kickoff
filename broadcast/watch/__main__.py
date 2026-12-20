"""python3 -m broadcast.watch run --root . [--date YYYY-MM-DD] [--watchlist PATH] [--cache DIR]"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .watcher import WatchLocked, run


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-watch", description="Observe watched repositories and write hashed daily deltas (PREREG-001 M1)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="Observe every source in the watchlist once for a watch date")
    p.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("--watchlist", type=Path, default=None)
    p.add_argument("--date", default=None, help="Watch date (America/New_York); default today")
    p.add_argument("--cache", type=Path, default=None, help="Mirror cache directory; default ~/.cache/metaspn-watch")
    p.add_argument("--human-minutes", type=float, default=None, help="Human intervention time for this run, for the CTE-001 receipt")
    a = ap.parse_args(argv)
    wl = a.watchlist or a.root / "broadcast" / "watch" / "watchlist.json"
    try:
        summary = run(a.root, wl, watch_date=a.date, cache=a.cache, human_minutes=a.human_minutes)
    except WatchLocked as exc:
        print(json.dumps({"error": str(exc)}))
        return 3
    print(json.dumps(summary, indent=2))
    return 0 if summary["completeness"]["unavailable"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
