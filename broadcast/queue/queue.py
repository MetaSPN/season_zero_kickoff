"""Production request queue (PREREG-001): Leo's requests wait here until the daily production freeze.

  python3 -m broadcast.queue add --text "<request, in Leo's words>" [--task "<interpreted task>" ...] [--received-at ISO]
  python3 -m broadcast.queue list [--status queued]
  python3 -m broadcast.queue set R-20261219-001 --status done --note "..."

Each request is one JSON file in broadcast/queue/requests/. Requests are never deleted. Status moves
queued -> in_progress -> done | blocked | declined, and each change is appended to `history`.
The freeze processes every `queued` request in one batch and writes broadcast/runbook/<date>.md.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/New_York")
STATUSES = ("queued", "in_progress", "done", "blocked", "declined")
QDIR = Path("broadcast/queue/requests")


def _now() -> str:
    return _dt.datetime.now(TZ).replace(microsecond=0).isoformat()


def _write(path: Path, obj: dict) -> None:
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def add(root: Path, text: str, tasks: list[str], received_at: str | None = None, source: str = "Leo Guinan, studio chat") -> dict:
    qdir = root / QDIR
    qdir.mkdir(parents=True, exist_ok=True)
    received_at = received_at or _now()
    day = received_at[:10].replace("-", "")
    n = 1 + max([int(p.stem.rsplit("-", 1)[1]) for p in qdir.glob(f"R-{day}-*.json")] or [0])
    rid = f"R-{day}-{n:03d}"
    req = {"schema_version": "0.1", "request_id": rid, "received_at": received_at, "source": source,
           "text": text, "tasks": [{"task": t, "status": "queued"} for t in tasks], "status": "queued",
           "history": [{"at": _now(), "status": "queued", "note": "received"}]}
    _write(qdir / f"{rid}.json", req)
    return req


def load(root: Path, status: str | None = None) -> list[dict]:
    reqs = [json.loads(p.read_text()) for p in sorted((root / QDIR).glob("R-*.json"))]
    return [r for r in reqs if status is None or r["status"] == status]


def set_status(root: Path, rid: str, status: str, note: str = "", task_index: int | None = None) -> dict:
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    path = root / QDIR / f"{rid}.json"
    req = json.loads(path.read_text())
    if task_index is not None:
        req["tasks"][task_index]["status"] = status
        if note:
            req["tasks"][task_index]["note"] = note
    else:
        req["status"] = status
    req["history"].append({"at": _now(), "status": status, "task_index": task_index, "note": note})
    _write(path, req)
    return req


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-queue")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--text", required=True)
    a.add_argument("--task", action="append", default=[])
    a.add_argument("--received-at")
    l = sub.add_parser("list")
    l.add_argument("--status", choices=STATUSES)
    s = sub.add_parser("set")
    s.add_argument("request_id")
    s.add_argument("--status", required=True, choices=STATUSES)
    s.add_argument("--note", default="")
    s.add_argument("--task-index", type=int)
    for p in (a, l, s):
        p.add_argument("--root", type=Path, default=Path("."))
    x = ap.parse_args(argv)
    if x.cmd == "add":
        print(json.dumps(add(x.root, x.text, x.task, x.received_at), indent=2, ensure_ascii=False))
    elif x.cmd == "list":
        for r in load(x.root, x.status):
            print(f"{r['request_id']}  {r['status']:<11} {r['received_at']}  {r['text'][:80]}")
    else:
        print(json.dumps(set_status(x.root, x.request_id, x.status, x.note, x.task_index), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
