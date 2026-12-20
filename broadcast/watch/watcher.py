"""PREREG-001 milestone M1: a configuration-driven repository watcher (CTE-001 instrumented).

For each source in a watchlist, observe its public git repository and write an immutable,
hashed observation against the last successful observation. Uses the standard library and
the git binary only: no API tokens, no network calls other than git fetches of watched repos.

Layout under broadcast/watch/:
  observations/<date>/<run_id>/<source_id>.json   immutable per-run observations
  observations/<date>/<run_id>/receipt.json        CTE-001 run receipt (hash-chained)
  daily/<date>.json                                daily view derived from all runs of that date
  state/<source_id>.json                           last successful observation (advanced on success only)
  state/receipt_head.json                          hash of the latest receipt

Freshness statuses (PREREG-001 freshness rule), from git observations only:
  baseline | new_developments | verified_no_change | observation_unavailable
"""
from __future__ import annotations

import datetime as _dt
import fcntl
import hashlib
import json
import os
import resource
import subprocess
import time
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

SCHEMA_VERSION = "0.2"
TZ = ZoneInfo("America/New_York")
MAX_COMMITS = 200
MAX_FILES = 100
STATUS_ORDER = ["new_developments", "baseline", "verified_no_change", "observation_unavailable"]

OBSERVATION_BOUNDARY = {
    "observes": [
        "branch and tag refs (added, removed, moved; fast-forward or not)",
        "first-parent commits on the default branch: commit time, subject, changed paths",
        "commits introduced by moved or added refs, for classification only",
        "default-branch changes and history rewrites",
    ],
    "does_not_observe": [
        "GitHub releases (only the git tags behind them)",
        "pull requests, reviews, issues, discussions and comments",
        "CI runs, deployments, stars, forks and other platform metadata",
        "file contents (mirrors are fetched without blobs)",
        "author identities beyond what commit subjects contain",
    ],
}


class GitError(RuntimeError):
    pass


class WatchLocked(RuntimeError):
    """Another watcher run holds the state lock."""


def _atomic_write(path: Path, text: str) -> None:
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _git(args: list[str], cwd: Path | None = None, timeout: int = 300) -> str:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="true")
    proc = subprocess.run(["git", "-c", "protocol.file.allow=always"] + args, cwd=cwd, capture_output=True,
                          text=True, timeout=timeout, env=env)
    if proc.returncode != 0:
        raise GitError(f"git {' '.join(args[:2])} failed: {proc.stderr.strip()[:400]}")
    return proc.stdout


def canonical_sha256(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def _with_hash(obj: dict[str, Any]) -> dict[str, Any]:
    obj.pop("payload_sha256", None)
    obj["payload_sha256"] = canonical_sha256(obj)
    return obj


def _dir_bytes(path: Path) -> int:
    total = 0
    for p in path.rglob("*"):
        try:
            if p.is_file():
                total += p.stat().st_size
        except OSError:
            pass
    return total


def _mirror(cache: Path, source_id: str, url: str) -> tuple[Path, bool]:
    path = cache / f"{source_id}.git"
    warm = path.exists()
    if not warm:
        path.mkdir(parents=True)
        _git(["init", "--bare", "-q"], cwd=path)
        _git(["remote", "add", "origin", url], cwd=path)
        _git(["config", "remote.origin.fetch", "+refs/heads/*:refs/heads/*"], cwd=path)
        _git(["config", "--add", "remote.origin.fetch", "+refs/tags/*:refs/tags/*"], cwd=path)
    else:
        _git(["remote", "set-url", "origin", url], cwd=path)
    _git(["fetch", "-q", "--prune", "--filter=blob:none", "origin"], cwd=path, timeout=900)
    return path, warm


def _default_branch(url: str) -> str:
    for line in _git(["ls-remote", "--symref", url, "HEAD"], timeout=120).splitlines():
        if line.startswith("ref:") and line.endswith("\tHEAD"):
            return line.split()[1]
    raise GitError("remote did not report a default branch")


def _refs(mirror: Path) -> dict[str, str]:
    refs = {}
    for line in _git(["for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", "refs/tags"], cwd=mirror).splitlines():
        name, sha = line.rsplit(" ", 1)
        refs[name] = sha
    return refs


def _ok(args: list[str], cwd: Path) -> bool:
    return subprocess.run(["git"] + args, cwd=cwd, capture_output=True).returncode == 0


def _classify(files: list[dict[str, str]], prefixes: list[str]) -> str:
    if not prefixes or not files:
        return "research"
    inst = [any(f["path"] == p.rstrip("/") or f["path"].startswith(p) for p in prefixes) for f in files]
    return "instrumentation" if all(inst) else ("research" if not any(inst) else "mixed")


def _commit(mirror: Path, sha: str, prefixes: list[str]) -> dict[str, Any]:
    sha_full, committed_at, parents, subject = _git(["show", "-s", "--format=%H%x1f%cI%x1f%P%x1f%s", sha], cwd=mirror).rstrip("\n").split("\x1f", 3)
    parent_list = parents.split()
    if parent_list:
        diff = _git(["diff", "--name-status", "--no-renames", parent_list[0], sha_full], cwd=mirror)
    else:
        diff = _git(["diff-tree", "--root", "--no-commit-id", "--name-status", "--no-renames", "-r", sha_full], cwd=mirror)
    files = [{"status": s, "path": p} for s, p in (line.split("\t", 1) for line in diff.splitlines() if "\t" in line)]
    return {"sha": sha_full, "committed_at": committed_at, "subject": subject, "is_merge": len(parent_list) > 1,
            "class": _classify(files, prefixes), "files_changed_count": len(files),
            "files_changed": files[:MAX_FILES], "files_truncated": len(files) > MAX_FILES}


def _range_classes(mirror: Path, include: str, exclude: list[str], prefixes: list[str]) -> dict[str, Any]:
    """Classify the commits reachable from `include` but not from `exclude` (capped)."""
    known = [e for e in exclude if _ok(["cat-file", "-e", f"{e}^{{commit}}"], mirror)]
    shas = _git(["rev-list", "--max-count", str(MAX_COMMITS + 1), include] + [f"^{e}" for e in known], cwd=mirror).split()
    truncated = len(shas) > MAX_COMMITS
    shas = shas[:MAX_COMMITS]
    counts = {"research": 0, "instrumentation": 0, "mixed": 0}
    for s in shas:
        counts[_commit(mirror, s, prefixes)["class"]] += 1
    if not shas:
        cls = "none"
    elif truncated:
        cls = "uncertain"  # unseen commits are never assumed to be instrumentation
    elif counts["instrumentation"] == len(shas):
        cls = "instrumentation"
    else:
        cls = "research"
    return {"commits_classified": len(shas), "truncated": truncated, "class_counts": counts, "class": cls}


def observe(source: dict[str, Any], prev: dict[str, Any] | None, cache: Path, now_utc: str) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, Any]]:
    """Return (observation, new_state, meta). new_state is None when the observation failed.
    Every failure, at any stage, becomes observation_unavailable for this source only."""
    sid, url = source["source_id"], source["url"]
    prefixes = list(source.get("instrumentation_paths", []))
    base = {"schema_version": SCHEMA_VERSION, "source_id": sid, "label": source.get("label", sid), "url": url,
            "observed_at_utc": now_utc, "observation_boundary": OBSERVATION_BOUNDARY, "instrumentation_paths": prefixes}
    meta: dict[str, Any] = {"cache": None, "mirror_bytes_before": None, "mirror_bytes_after": None}
    stage = "fetch"
    try:
        mpath = cache / f"{sid}.git"
        meta["mirror_bytes_before"] = _dir_bytes(mpath) if mpath.exists() else 0
        mirror, warm = _mirror(cache, sid, url)
        meta["cache"] = "warm" if warm else "cold"
        meta["mirror_bytes_after"] = _dir_bytes(mirror)
        stage = "refs"
        default_ref = _default_branch(url)
        refs = _refs(mirror)
        head_after = refs.get(default_ref)
        state = {"schema_version": SCHEMA_VERSION, "source_id": sid, "url": url, "observed_at_utc": now_utc,
                 "default_branch": default_ref, "refs": refs}
        if prev is None:
            obs = {**base, "status": "baseline", "default_branch": default_ref, "head": {"before": None, "after": head_after},
                   "ref_count": len(refs), "refs": sorted([{"ref": r, "sha": s} for r, s in refs.items()], key=lambda x: x["ref"]),
                   "research_change": False, "instrumentation_change": False,
                   "new_commits": [], "refs_added": [], "refs_removed": [], "refs_moved": []}
            return obs, state, meta

        stage = "analysis"
        old = prev.get("refs", {})
        old_shas = sorted(set(old.values()))
        prev_default = prev.get("default_branch")
        head_before = old.get(default_ref) if prev_default == default_ref else old.get(prev_default or "", None)
        added = []
        for r in sorted(set(refs) - set(old)):
            added.append({"ref": r, "sha": refs[r], **_range_classes(mirror, refs[r], old_shas, prefixes)})
        removed = sorted([{"ref": r, "sha": old[r]} for r in old if r not in refs], key=lambda x: x["ref"])
        moved = []
        for r in sorted(set(refs) & set(old)):
            if refs[r] != old[r]:
                ff = _ok(["merge-base", "--is-ancestor", old[r], refs[r]], mirror)
                moved.append({"ref": r, "before": old[r], "after": refs[r], "fast_forward": ff,
                              **_range_classes(mirror, refs[r], [old[r]], prefixes)})

        new_commits: list[dict[str, Any]] = []
        rewritten = truncated = False
        if head_before and head_after and head_before != head_after:
            if _ok(["merge-base", "--is-ancestor", head_before, head_after], mirror):
                shas = _git(["rev-list", "--reverse", "--first-parent", f"{head_before}..{head_after}"], cwd=mirror).split()
            else:
                rewritten = True
                known = _ok(["cat-file", "-e", f"{head_before}^{{commit}}"], mirror)
                shas = _git(["rev-list", "--reverse", "--first-parent", head_after, f"^{head_before}"], cwd=mirror).split() if known else []
            truncated = len(shas) > MAX_COMMITS
            new_commits = [_commit(mirror, s, prefixes) for s in shas[-MAX_COMMITS:]]

        default_changed = prev_default != default_ref
        uncertain = truncated or any(x["class"] == "uncertain" for x in added + moved)
        research = (default_changed or rewritten or bool(removed) or uncertain
                    or any(c["class"] != "instrumentation" for c in new_commits)
                    or any(x["class"] != "instrumentation" for x in added + moved))
        instrumentation = (any(c["class"] in ("instrumentation", "mixed") for c in new_commits)
                           or any(x["class_counts"]["instrumentation"] + x["class_counts"]["mixed"] > 0 for x in added + moved))
        obs = {**base, "status": "new_developments" if research else "verified_no_change",
               "research_change": research, "instrumentation_change": instrumentation,
               "classification_uncertain": uncertain,
               "previous_observed_at_utc": prev.get("observed_at_utc"),
               "default_branch": default_ref, "default_branch_changed": default_changed,
               "head": {"before": head_before, "after": head_after}, "history_rewritten": rewritten,
               "new_commits": new_commits, "new_commits_truncated": truncated,
               "refs_added": added, "refs_removed": removed, "refs_moved": moved}
        return obs, state, meta
    except Exception as exc:  # isolate every failure to this source
        return {**base, "status": "observation_unavailable", "failed_stage": stage,
                "error": f"{type(exc).__name__}: {str(exc)[:400]}"}, None, meta


def build_daily(watch_dir: Path, watch_date: str) -> dict[str, Any]:
    """Derive the daily view from every immutable run of that date."""
    day = watch_dir / "observations" / watch_date
    runs = sorted(p for p in day.iterdir() if p.is_dir()) if day.exists() else []
    per: dict[str, dict[str, Any]] = {}
    receipts = []
    for rd in runs:
        rc = rd / "receipt.json"
        if rc.exists():
            r = json.loads(rc.read_text())
            receipts.append({"run_id": rd.name, "receipt_sha256": r.get("payload_sha256")})
        for f in sorted(rd.glob("*.json")):
            if f.name == "receipt.json":
                continue
            o = json.loads(f.read_text())
            if "source_id" not in o:  # e.g. a legacy run summary
                continue
            e = per.setdefault(o["source_id"], {"source_id": o["source_id"], "label": o.get("label"), "runs": [],
                                                 "new_commits": {}, "ref_events": []})
            e["runs"].append({"run_id": rd.name, "status": o["status"], "observation_sha256": o.get("payload_sha256")})
            for c in o.get("new_commits", []):
                e["new_commits"].setdefault(c["sha"], {k: c.get(k) for k in ("sha", "committed_at", "subject", "class")})
            for kind in ("refs_added", "refs_removed", "refs_moved"):
                for x in o.get(kind, []):
                    e["ref_events"].append({"run_id": rd.name, "kind": kind[5:], "ref": x["ref"], "class": x.get("class")})
    sources = []
    for sid in sorted(per):
        e = per[sid]
        statuses = [r["status"] for r in e["runs"]]
        status = next(s for s in STATUS_ORDER if s in statuses)
        commits = list(e["new_commits"].values())
        sources.append({**e, "status": status, "new_commits": commits,
                        "research_commits": sum(1 for c in commits if c.get("class") != "instrumentation"),
                        "instrumentation_commits": sum(1 for c in commits if c.get("class") == "instrumentation")})
    daily = {"schema_version": SCHEMA_VERSION, "watch_date": watch_date, "derived_from_runs": [r.name for r in runs],
             "receipts": receipts, "sources": sources,
             "rule": "daily status is the most informative status across that date's runs (new_developments > baseline > verified_no_change > unavailable); runs are never overwritten; each run's receipt is in its own run directory (receipts list = those present when this view was derived)"}
    return _with_hash(daily)


def run(root: Path, watchlist_path: Path, watch_date: str | None = None, cache: Path | None = None,
        now_utc: str | None = None, human_minutes: float | None = None) -> dict[str, Any]:
    t0, ru0, rc0 = time.monotonic(), resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    root = Path(root)
    watch_dir = root / "broadcast" / "watch"
    wl = json.loads(Path(watchlist_path).read_text())
    now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0)
    now_utc = now_utc or now.isoformat().replace("+00:00", "Z")
    watch_date = watch_date or _dt.datetime.fromisoformat(now_utc.replace("Z", "+00:00")).astimezone(TZ).date().isoformat()
    cache = Path(cache or os.environ.get("METASPN_WATCH_CACHE", Path.home() / ".cache" / "metaspn-watch"))
    cache.mkdir(parents=True, exist_ok=True)
    state_dir = watch_dir / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    lock_fh = open(state_dir / ".lock", "w")
    try:
        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        lock_fh.close()
        raise WatchLocked("another watcher run holds broadcast/watch/state/.lock") from exc
    try:
        return _run_locked(watch_dir, state_dir, wl, watch_date, cache, now_utc, human_minutes, t0, ru0, rc0)
    finally:
        fcntl.flock(lock_fh, fcntl.LOCK_UN)
        lock_fh.close()


def _run_locked(watch_dir, state_dir, wl, watch_date, cache, now_utc, human_minutes, t0, ru0, rc0) -> dict[str, Any]:
    run_id = now_utc.replace("-", "").replace(":", "")
    run_dir = watch_dir / "observations" / watch_date / run_id
    n = 1
    while run_dir.exists():
        n += 1
        run_dir = watch_dir / "observations" / watch_date / f"{run_id}-{n}"
    run_dir.mkdir(parents=True)

    inputs, outputs, per_source, failures = {}, {}, [], []
    for source in wl["sources"]:
        sid = source["source_id"]
        state_path = state_dir / f"{sid}.json"
        prev = json.loads(state_path.read_text()) if state_path.exists() else None
        inputs[sid] = canonical_sha256(prev) if prev is not None else None
        try:
            obs, new_state, meta = observe(source, prev, cache, now_utc)
        except Exception as exc:  # belt and braces: observe() already isolates failures
            obs, new_state, meta = ({"schema_version": SCHEMA_VERSION, "source_id": sid, "url": source.get("url"),
                                     "observed_at_utc": now_utc, "status": "observation_unavailable",
                                     "failed_stage": "unknown", "error": f"{type(exc).__name__}: {exc}"[:400]}, None, {})
        obs["watch_date"] = watch_date
        obs["run_id"] = run_dir.name
        _with_hash(obs)
        _atomic_write(run_dir / f"{sid}.json", json.dumps(obs, indent=2, ensure_ascii=False) + "\n")
        outputs[sid] = obs["payload_sha256"]
        if new_state is not None:
            _atomic_write(state_path, json.dumps(new_state, indent=2, ensure_ascii=False) + "\n")
        else:
            failures.append({"source_id": sid, "stage": obs.get("failed_stage"), "error": obs.get("error")})
        per_source.append({"source_id": sid, "status": obs["status"], "cache": meta.get("cache"),
                           "mirror_bytes_before": meta.get("mirror_bytes_before"), "mirror_bytes_after": meta.get("mirror_bytes_after"),
                           "research_change": obs.get("research_change"), "instrumentation_change": obs.get("instrumentation_change"),
                           "new_commits": len(obs.get("new_commits", []))})

    # derive the daily view before stopping the clock, so its cost is counted
    daily_dir = watch_dir / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    daily = build_daily(watch_dir, watch_date)
    _atomic_write(daily_dir / f"{watch_date}.json", json.dumps(daily, indent=2, ensure_ascii=False) + "\n")
    ru1, rc1 = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (ru1.ru_utime - ru0.ru_utime) + (ru1.ru_stime - ru0.ru_stime) + (rc1.ru_utime - rc0.ru_utime) + (rc1.ru_stime - rc0.ru_stime)
    storage = sum(s["mirror_bytes_after"] or 0 for s in per_source)
    transfer = sum(max(0, (s["mirror_bytes_after"] or 0) - (s["mirror_bytes_before"] or 0)) for s in per_source)
    head_path = state_dir / "receipt_head.json"
    parent = json.loads(head_path.read_text())["receipt_sha256"] if head_path.exists() else None
    watcher_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    receipt = {
        "schema_version": SCHEMA_VERSION, "receipt_type": "watch_run", "experiment": "CTE-001",
        "run_id": run_dir.name, "watch_date": watch_date, "started_at_utc": now_utc,
        "watcher_version_sha256": watcher_sha, "watchlist_id": wl.get("watchlist_id"), "watchlist_sha256": canonical_sha256(wl),
        "inputs_state_sha256": inputs, "outputs_observation_sha256": outputs,
        "completeness": {"sources": len(wl["sources"]), "observed": len(wl["sources"]) - len(failures), "unavailable": len(failures)},
        "failures": failures, "per_source": per_source,
        "cost": {"usd": 0.0, "tokens": 0, "cpu_seconds": round(cpu, 3), "wall_clock_seconds": round(time.monotonic() - t0, 3),
                 "storage_bytes": storage, "measured_energy_joules": None, "human_minutes": human_minutes,
                 "notes": "No paid services. Machine cost not priced. Timed from start through observations, state and daily derivation; excludes only serializing this receipt and the chain head (milliseconds). Network transfer approximated by mirror growth; energy unmetered (MIS-008)."},
        "network_transfer_bytes_approx": transfer,
        "parent_receipt_sha256": parent,
        "hashference_compatibility": "unverified: content-addressed and hash-chained; no Hashference spec in this repository",
    }
    _with_hash(receipt)
    _atomic_write(run_dir / "receipt.json", json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    _atomic_write(head_path, json.dumps({"receipt_sha256": receipt["payload_sha256"], "run_id": run_dir.name, "watch_date": watch_date}, indent=2) + "\n")
    return {"run_id": run_dir.name, "watch_date": watch_date, "receipt_sha256": receipt["payload_sha256"],
            "completeness": receipt["completeness"], "cost": receipt["cost"],
            "sources": [{"source_id": s["source_id"], "status": s["status"], "research_change": s["research_change"],
                         "instrumentation_change": s["instrumentation_change"], "new_commits": s["new_commits"], "cache": s["cache"]} for s in per_source]}
