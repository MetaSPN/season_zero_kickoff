"""PREREG-001 milestone M1: a configuration-driven repository watcher.

For each source in a watchlist, observe its public git repository once per watch date and
write a structured, hashed delta against the last successful observation. It uses plain git
(standard library + the git binary), with no API tokens and no network calls other than git
fetches of the watched repositories.

Freshness statuses (PREREG-001, freshness rule):
  baseline               first successful observation; nothing to compare against
  new_developments       refs or the default branch moved since the last observation
  verified_no_change     observed successfully; nothing moved
  observation_unavailable the observation failed; the previous state is kept unchanged
News is never manufactured: a source's status comes only from what git reports.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

SCHEMA_VERSION = "0.1"
TZ = ZoneInfo("America/New_York")
MAX_COMMITS = 200
MAX_FILES = 100


class GitError(RuntimeError):
    pass


def _git(args: list[str], cwd: Path | None = None, timeout: int = 300) -> str:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="true")
    cmd = ["git", "-c", "protocol.file.allow=always"] + args
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    if proc.returncode != 0:
        raise GitError(f"git {' '.join(args[:2])} failed: {proc.stderr.strip()[:400]}")
    return proc.stdout


def canonical_sha256(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def _mirror(cache: Path, source_id: str, url: str) -> Path:
    path = cache / f"{source_id}.git"
    if not path.exists():
        path.mkdir(parents=True)
        _git(["init", "--bare", "-q"], cwd=path)
        _git(["remote", "add", "origin", url], cwd=path)
        _git(["config", "remote.origin.fetch", "+refs/heads/*:refs/heads/*"], cwd=path)
        _git(["config", "--add", "remote.origin.fetch", "+refs/tags/*:refs/tags/*"], cwd=path)
    else:
        _git(["remote", "set-url", "origin", url], cwd=path)
    _git(["fetch", "-q", "--prune", "--filter=blob:none", "origin"], cwd=path, timeout=900)
    return path


def _default_branch(url: str) -> str:
    out = _git(["ls-remote", "--symref", url, "HEAD"], timeout=120)
    for line in out.splitlines():
        if line.startswith("ref:") and line.endswith("\tHEAD"):
            return line.split()[1]
    raise GitError("remote did not report a default branch")


def _refs(mirror: Path) -> dict[str, str]:
    out = _git(["for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", "refs/tags"], cwd=mirror)
    refs = {}
    for line in out.splitlines():
        name, sha = line.rsplit(" ", 1)
        refs[name] = sha
    return refs


def _is_ancestor(mirror: Path, a: str, b: str) -> bool:
    proc = subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=mirror, capture_output=True)
    return proc.returncode == 0


def _commit(mirror: Path, sha: str) -> dict[str, Any]:
    sha_full, committed_at, parents, subject = _git(["show", "-s", "--format=%H%x1f%cI%x1f%P%x1f%s", sha], cwd=mirror).rstrip("\n").split("\x1f", 3)
    parent_list = parents.split()
    if parent_list:
        diff = _git(["diff", "--name-status", "--no-renames", parent_list[0], sha_full], cwd=mirror)
    else:
        diff = _git(["diff-tree", "--root", "--no-commit-id", "--name-status", "--no-renames", "-r", sha_full], cwd=mirror)
    files = []
    for line in diff.splitlines():
        if "\t" in line:
            status, path = line.split("\t", 1)
            files.append({"status": status, "path": path})
    return {
        "sha": sha_full,
        "committed_at": committed_at,
        "subject": subject,
        "is_merge": len(parent_list) > 1,
        "files_changed_count": len(files),
        "files_changed": files[:MAX_FILES],
        "files_truncated": len(files) > MAX_FILES,
    }


def _rev_count(mirror: Path, a: str, b: str) -> int | None:
    try:
        return int(_git(["rev-list", "--count", f"{a}..{b}"], cwd=mirror).strip())
    except GitError:
        return None


def observe(source: dict[str, Any], prev: dict[str, Any] | None, cache: Path, now_utc: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Return (delta, new_state). new_state is None when the observation failed."""
    sid, url = source["source_id"], source["url"]
    base = {"schema_version": SCHEMA_VERSION, "source_id": sid, "label": source.get("label", sid), "url": url, "observed_at_utc": now_utc}
    try:
        mirror = _mirror(cache, sid, url)
        default_ref = _default_branch(url)
        refs = _refs(mirror)
    except (GitError, subprocess.TimeoutExpired, OSError) as exc:
        return {**base, "status": "observation_unavailable", "error": str(exc)[:400]}, None

    head_after = refs.get(default_ref)
    state = {"schema_version": SCHEMA_VERSION, "source_id": sid, "url": url, "observed_at_utc": now_utc, "default_branch": default_ref, "refs": refs}
    if prev is None:
        delta = {**base, "status": "baseline", "default_branch": default_ref, "head": {"before": None, "after": head_after},
                 "ref_count": len(refs), "refs": sorted([{"ref": r, "sha": s} for r, s in refs.items()], key=lambda x: x["ref"]),
                 "new_commits": [], "refs_added": [], "refs_removed": [], "refs_moved": []}
        return delta, state

    old = prev.get("refs", {})
    head_before = old.get(default_ref) if prev.get("default_branch") == default_ref else old.get(prev.get("default_branch", ""), None)
    added = sorted([{"ref": r, "sha": refs[r]} for r in refs if r not in old], key=lambda x: x["ref"])
    removed = sorted([{"ref": r, "sha": old[r]} for r in old if r not in refs], key=lambda x: x["ref"])
    moved = []
    for r in sorted(set(refs) & set(old)):
        if refs[r] != old[r]:
            ff = _is_ancestor(mirror, old[r], refs[r])
            moved.append({"ref": r, "before": old[r], "after": refs[r], "fast_forward": ff, "commits_ahead": _rev_count(mirror, old[r], refs[r]) if ff else None})

    new_commits: list[dict[str, Any]] = []
    history_rewritten = False
    truncated = False
    if head_before and head_after and head_before != head_after:
        if _is_ancestor(mirror, head_before, head_after):
            shas = _git(["rev-list", "--reverse", "--first-parent", f"{head_before}..{head_after}"], cwd=mirror).split()
        else:
            history_rewritten = True
            known = subprocess.run(["git", "cat-file", "-e", f"{head_before}^{{commit}}"], cwd=mirror, capture_output=True).returncode == 0
            shas = _git(["rev-list", "--reverse", "--first-parent", head_after, f"^{head_before}"], cwd=mirror).split() if known else []
        truncated = len(shas) > MAX_COMMITS
        new_commits = [_commit(mirror, s) for s in shas[-MAX_COMMITS:]]

    changed = bool(added or removed or moved or prev.get("default_branch") != default_ref)
    delta = {**base, "status": "new_developments" if changed else "verified_no_change",
             "previous_observed_at_utc": prev.get("observed_at_utc"),
             "default_branch": default_ref, "default_branch_changed": prev.get("default_branch") != default_ref,
             "head": {"before": head_before, "after": head_after}, "history_rewritten": history_rewritten,
             "new_commits": new_commits, "new_commits_truncated": truncated,
             "refs_added": added, "refs_removed": removed, "refs_moved": moved}
    return delta, state


def run(root: Path, watchlist_path: Path, watch_date: str | None = None, cache: Path | None = None, now_utc: str | None = None) -> dict[str, Any]:
    root = Path(root)
    watch_dir = root / "broadcast" / "watch"
    wl = json.loads(Path(watchlist_path).read_text())
    now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0)
    now_utc = now_utc or now.isoformat().replace("+00:00", "Z")
    watch_date = watch_date or now.astimezone(TZ).date().isoformat()
    cache = Path(cache or os.environ.get("METASPN_WATCH_CACHE", Path.home() / ".cache" / "metaspn-watch"))
    cache.mkdir(parents=True, exist_ok=True)
    out_dir = watch_dir / "deltas" / watch_date
    state_dir = watch_dir / "state"
    out_dir.mkdir(parents=True, exist_ok=True)
    state_dir.mkdir(parents=True, exist_ok=True)

    entries = []
    for source in wl["sources"]:
        state_path = state_dir / f"{source['source_id']}.json"
        prev = json.loads(state_path.read_text()) if state_path.exists() else None
        delta, new_state = observe(source, prev, cache, now_utc)
        delta["watch_date"] = watch_date
        delta["payload_sha256"] = canonical_sha256(delta)
        (out_dir / f"{source['source_id']}.json").write_text(json.dumps(delta, indent=2, ensure_ascii=False) + "\n")
        if new_state is not None:
            state_path.write_text(json.dumps(new_state, indent=2, ensure_ascii=False) + "\n")
        entries.append({"source_id": source["source_id"], "status": delta["status"],
                        "new_commits": len(delta.get("new_commits", [])),
                        "refs_added": len(delta.get("refs_added", [])), "refs_removed": len(delta.get("refs_removed", [])),
                        "refs_moved": len(delta.get("refs_moved", [])),
                        "delta_sha256": delta["payload_sha256"]})

    summary = {"schema_version": SCHEMA_VERSION, "watch_date": watch_date, "run_at_utc": now_utc,
               "watchlist_id": wl.get("watchlist_id"), "watchlist_sha256": canonical_sha256(wl), "sources": entries,
               "freshness_rule": "statuses come only from git observations; no-change and unavailable days are reported as such"}
    summary["payload_sha256"] = canonical_sha256(summary)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    return summary
