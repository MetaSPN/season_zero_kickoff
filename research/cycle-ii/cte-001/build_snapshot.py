"""CTE-001 §3: build the frozen planted-change snapshot and its answer key.

  python3 research/cycle-ii/cte-001/build_snapshot.py --mirrors /tmp/watchcache --out /tmp/cte001

1. Copy each watched mirror (hardlinks; no network), reset its refs to the exact day-0 baseline
   refs recorded in broadcast/watch/observations/2026-12-19/20261219T210154Z/.
2. Plant a scripted set of changes with git plumbing and fixed timestamps, so the result is
   reproducible: commits, a new branch, a deleted branch, a non-fast-forward move,
   instrumentation-only and mixed commits, a range over the 200-commit cap, and an unreachable source.
3. Write the answer key from the plan itself (known by construction), plus the shared inputs every
   arm receives: the previous observation (day-0 state) and the task watchlist.
The answer key never consults the watcher.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DAY0 = ROOT / "broadcast/watch/observations/2026-12-19/20261219T210154Z"
DATE = "2026-12-20T12:00:00-05:00"
CAP = 200


def git(repo: Path, *args: str, env: dict | None = None, inp: str | None = None) -> str:
    e = dict(os.environ, GIT_AUTHOR_NAME="CTE-001 planter", GIT_AUTHOR_EMAIL="cte001@example.invalid",
             GIT_COMMITTER_NAME="CTE-001 planter", GIT_COMMITTER_EMAIL="cte001@example.invalid",
             GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE, **(env or {}))
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=e, input=inp)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout.strip()


def put_path(repo: Path, tree: str | None, parts: list[str], blob: str) -> str:
    """Return a new tree id equal to `tree` with file `parts` set to `blob` (trees only; no blobs read)."""
    entries = []
    if tree:
        for line in git(repo, "ls-tree", tree).splitlines():
            meta, name = line.split("\t", 1)
            entries.append((meta.split(), name))
    head, rest = parts[0], parts[1:]
    out, done = [], False
    for (mode, typ, oid), name in entries:
        if name == head:
            done = True
            if rest:
                out.append(f"040000 tree {put_path(repo, oid if typ == 'tree' else None, rest, blob)}\t{name}")
            else:
                out.append(f"100644 blob {blob}\t{name}")
        else:
            out.append(f"{mode} {typ} {oid}\t{name}")
    if not done:
        out.append(f"040000 tree {put_path(repo, None, rest, blob)}\t{head}" if rest else f"100644 blob {blob}\t{head}")
    return git(repo, "mktree", "--missing", inp="\n".join(out) + "\n")


def plant(repo: Path, parent: str | None, files: list[str], msg: str) -> str:
    tree = git(repo, "rev-parse", f"{parent}^{{tree}}") if parent else None
    for f in files:
        blob = git(repo, "hash-object", "-w", "--stdin", inp=f"CTE-001 planted content: {f} / {msg}\n")
        tree = put_path(repo, tree, f.split("/"), blob)
    args = ["commit-tree", tree, "-m", msg] + (["-p", parent] if parent else [])
    return git(repo, *args)


def files_of(repo: Path, sha: str) -> list[dict[str, str]]:
    par = git(repo, "rev-parse", f"{sha}^")
    out = git(repo, "diff", "--name-status", "--no-renames", par, sha)
    return [{"status": s, "path": p} for s, p in (l.split("\t", 1) for l in out.splitlines())]


def classify(paths: list[str], prefixes: list[str]) -> str:
    inst = [any(p == x.rstrip("/") or p.startswith(x) for x in prefixes) for p in paths]
    return "instrumentation" if prefixes and all(inst) else ("research" if not any(inst) else "mixed")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mirrors", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    out = a.out
    if out.exists():
        shutil.rmtree(out)
    (out / "remotes").mkdir(parents=True)
    (out / "inputs" / "state").mkdir(parents=True)
    wl = json.loads((ROOT / "broadcast/watch/watchlist.json").read_text())
    inst = {s["source_id"]: s.get("instrumentation_paths", []) for s in wl["sources"]}
    key = {"schema_version": "0.1", "experiment": "CTE-001", "snapshot_date": DATE, "sources": {}}
    task_sources = []

    for src in wl["sources"]:
        sid = src["source_id"]
        day0 = json.loads((DAY0 / f"{sid}.json").read_text())
        repo = out / "remotes" / f"{sid}.git"
        subprocess.run(["cp", "-al", str(a.mirrors / f"{sid}.git"), str(repo)], check=True)
        for k in ("remote.origin.url", "remote.origin.fetch", "remote.origin.promisor", "remote.origin.partialclonefilter"):
            subprocess.run(["git", "-C", str(repo), "config", "--unset-all", k], capture_output=True)
        git(repo, "config", "uploadpack.allowFilter", "true")
        git(repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        base_refs = {r["ref"]: r["sha"] for r in day0["refs"]}
        for ref in git(repo, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/tags").splitlines():
            if ref not in base_refs:
                git(repo, "update-ref", "-d", ref)
        for ref, sha in base_refs.items():
            git(repo, "update-ref", ref, sha)
        git(repo, "symbolic-ref", "HEAD", day0["default_branch"])
        (out / "inputs" / "state" / f"{sid}.json").write_text(json.dumps(
            {"schema_version": "0.2", "source_id": sid, "url": None, "observed_at_utc": day0["observed_at_utc"],
             "default_branch": day0["default_branch"], "refs": base_refs}, indent=2) + "\n")
        main_ref = day0["default_branch"]
        main0 = base_refs[main_ref]
        exp = {"status": "verified_no_change", "default_branch": main_ref, "new_commits": [], "refs_added": [],
               "refs_removed": [], "refs_moved": [], "classification_uncertain": False}

        if sid == "emad-dot-product":
            c1 = plant(repo, main0, ["cte001/plant-1.md"], "CTE-001 plant: research note 1")
            c2 = plant(repo, c1, ["cte001/plant-2.md", "README-cte001.md"], "CTE-001 plant: research note 2")
            git(repo, "update-ref", main_ref, c2)
            nb = plant(repo, main0, ["cte001/branch.md"], "CTE-001 plant: new branch")
            git(repo, "update-ref", "refs/heads/cte001-new", nb)
            gone = "refs/heads/docs/current-proof-scope"
            git(repo, "update-ref", "-d", gone)
            rw = "refs/heads/docs/lean-update-placement"
            rw_parent = git(repo, "rev-parse", f"{base_refs[rw]}^")
            rw_new = plant(repo, rw_parent, ["cte001/rewrite.md"], "CTE-001 plant: rewritten branch tip")
            git(repo, "update-ref", rw, rw_new)
            exp.update(status="new_developments",
                       new_commits=[{"sha": c, "subject": git(repo, "log", "-1", "--format=%s", c),
                                     "files_changed": files_of(repo, c),
                                     "class": classify([f["path"] for f in files_of(repo, c)], inst[sid])} for c in (c1, c2)],
                       refs_added=[{"ref": "refs/heads/cte001-new", "sha": nb, "class": "research"}],
                       refs_removed=[{"ref": gone, "sha": base_refs[gone]}],
                       refs_moved=sorted([{"ref": main_ref, "before": main0, "after": c2, "fast_forward": True, "class": "research"},
                                          {"ref": rw, "before": base_refs[rw], "after": rw_new, "fast_forward": False, "class": "research"}],
                                         key=lambda x: x["ref"]))
        elif sid == "season-zero-kickoff":
            i1 = plant(repo, main0, ["broadcast/watch/observations/cte001.json"], "CTE-001 plant: instrumentation only")
            m1 = plant(repo, i1, ["broadcast/watch/daily/cte001.json", "research/cte001-note.md"], "CTE-001 plant: mixed")
            git(repo, "update-ref", main_ref, m1)
            tip = main0
            for k in range(CAP + 5):
                tip = plant(repo, tip, [f"broadcast/watch/observations/bulk-{k:03d}.json"], f"CTE-001 plant: bulk instrumentation {k:03d}")
            git(repo, "update-ref", "refs/heads/cte001-bulk", tip)
            commits = []
            for c in (i1, m1):
                fc = files_of(repo, c)
                commits.append({"sha": c, "subject": git(repo, "log", "-1", "--format=%s", c), "files_changed": fc,
                                "class": classify([f["path"] for f in fc], inst[sid])})
            exp.update(status="new_developments", new_commits=commits,
                       refs_added=[{"ref": "refs/heads/cte001-bulk", "sha": tip, "class": "uncertain"}],
                       refs_moved=[{"ref": main_ref, "before": main0, "after": m1, "fast_forward": True, "class": "research"}],
                       classification_uncertain=True)
        # pequalnp-proofs: deliberately unchanged -> verified_no_change
        key["sources"][sid] = exp
        task_sources.append({**src, "url": repo.resolve().as_uri()})

    unreachable = {"source_id": "cte001-unreachable", "label": "Unreachable source (planted)", "kind": "git",
                   "url": (out / "remotes" / "does-not-exist.git").resolve().as_uri()}
    task_sources.append(unreachable)
    key["sources"][unreachable["source_id"]] = {"status": "observation_unavailable"}
    (out / "inputs" / "watchlist.json").write_text(json.dumps(
        {"schema_version": "0.1", "watchlist_id": "cte-001-snapshot", "sources": task_sources}, indent=2) + "\n")
    (out / "answer_key.json").write_text(json.dumps(key, indent=2) + "\n")
    print(json.dumps({sid: v["status"] for sid, v in key["sources"].items()}, indent=2))


if __name__ == "__main__":
    main()
