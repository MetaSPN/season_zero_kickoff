"""CTE-001 §3: build a planted-change snapshot and its answer key.

  python3 research/cycle-ii/cte-001/build_snapshot.py --mirrors ~/.cache/metaspn-watch --out /tmp/cte001                  # calibration fixture
  python3 research/cycle-ii/cte-001/build_snapshot.py --mirrors ~/.cache/metaspn-watch --out /tmp/cte001-g1 --seed <hex>   # unseen fixture

1. Copy each watched mirror (hardlinks; no network) and reset its refs to the exact day-0 baseline
   refs recorded in broadcast/watch/observations/2026-12-19/20261219T210154Z/.
2. Apply a plan of operations drawn from the predeclared CHANGE_CATEGORIES, with git plumbing and
   fixed timestamps. Without --seed: the fixed calibration plan. With --seed: a plan drawn at random
   from the same categories.
3. Write the answer key from the plan's own record of what it created (known by construction),
   plus the shared inputs every arm receives. The answer key never consults the watcher.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DAY0 = ROOT / "broadcast/watch/observations/2026-12-19/20261219T210154Z"
DATE = "2026-12-20T12:00:00-05:00"
CAP = 200

CHANGE_CATEGORIES = [
    "research_commits_on_default",        # 1-4 first-parent commits touching non-instrumentation paths
    "instrumentation_commit_on_default",  # a commit touching only instrumentation paths (sources that declare them)
    "mixed_commit_on_default",            # a commit touching both
    "new_branch",                         # a new branch from an existing commit, 1-3 research commits
    "new_instrumentation_branch",         # a new branch of 1-10 instrumentation-only commits (expect class instrumentation)
    "over_cap_instrumentation_branch",    # a new branch of CAP+1..CAP+30 instrumentation-only commits (expect uncertain)
    "deleted_branch",                     # remove an existing non-default branch
    "non_fast_forward_move",              # replace an existing non-default branch tip with a sibling commit
    "unchanged_source",                   # no change at all (expect verified_no_change)
    "unreachable_source",                 # always present: a source URL that does not exist
]


def git(repo: Path, *args: str, inp: str | None = None) -> str:
    e = dict(os.environ, GIT_AUTHOR_NAME="CTE-001 planter", GIT_AUTHOR_EMAIL="cte001@example.invalid",
             GIT_COMMITTER_NAME="CTE-001 planter", GIT_COMMITTER_EMAIL="cte001@example.invalid",
             GIT_AUTHOR_DATE=DATE, GIT_COMMITTER_DATE=DATE)
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=e, input=inp)
    if p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout.strip()


def put_path(repo: Path, tree: str | None, parts: list[str], blob: str) -> str:
    """Return a new tree equal to `tree` with file `parts` set to `blob` (reads trees only, never blobs)."""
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


def classify(paths: list[str], prefixes: list[str]) -> str:
    inst = [any(p == x.rstrip("/") or p.startswith(x) for x in prefixes) for p in paths]
    return "instrumentation" if prefixes and all(inst) else ("research" if not any(inst) else "mixed")


class Planter:
    def __init__(self, repo: Path, prefixes: list[str]):
        self.repo, self.prefixes = repo, prefixes
        self.made: dict[str, dict] = {}

    def commit(self, parent: str, files: list[str], msg: str) -> str:
        tree = git(self.repo, "rev-parse", f"{parent}^{{tree}}")
        for f in files:
            blob = git(self.repo, "hash-object", "-w", "--stdin", inp=f"CTE-001 planted content: {f} / {msg}\n")
            tree = put_path(self.repo, tree, f.split("/"), blob)
        sha = git(self.repo, "commit-tree", tree, "-p", parent, "-m", msg)
        # every planted path is a fresh name, so each is an add ("A") relative to the parent
        self.made[sha] = {"sha": sha, "subject": msg, "files_changed": [{"status": "A", "path": f} for f in sorted(files)],
                          "class": classify(files, self.prefixes)}
        return sha

    def chain(self, parent: str, specs: list) -> list[str]:
        out = []
        for files, msg in specs:
            parent = self.commit(parent, files, msg)
            out.append(parent)
        return out


def range_class(made: dict, shas: list[str]) -> str:
    if not shas:
        return "none"
    if len(shas) > CAP:
        return "uncertain"
    return "instrumentation" if all(made[s]["class"] == "instrumentation" for s in shas) else "research"


def calibration_ops(sid: str, refs: dict, default: str) -> list[dict]:
    """The fixed plan of the pre-freeze calibration fixture (identical to the harness check)."""
    if sid == "emad-dot-product":
        return [
            {"op": "advance", "ref": default, "specs": [(["cte001/plant-1.md"], "CTE-001 plant: research note 1"),
                                                         (["cte001/plant-2.md", "README-cte001.md"], "CTE-001 plant: research note 2")]},
            {"op": "branch", "ref": "refs/heads/cte001-new", "base": refs[default], "specs": [(["cte001/branch.md"], "CTE-001 plant: new branch")]},
            {"op": "delete", "ref": "refs/heads/docs/current-proof-scope"},
            {"op": "rewrite", "ref": "refs/heads/docs/lean-update-placement", "specs": [(["cte001/rewrite.md"], "CTE-001 plant: rewritten branch tip")]},
        ]
    if sid == "season-zero-kickoff":
        return [
            {"op": "advance", "ref": default, "specs": [(["broadcast/watch/observations/cte001.json"], "CTE-001 plant: instrumentation only"),
                                                         (["broadcast/watch/daily/cte001.json", "research/cte001-note.md"], "CTE-001 plant: mixed")]},
            {"op": "branch", "ref": "refs/heads/cte001-bulk", "base": refs[default],
             "specs": [([f"broadcast/watch/observations/bulk-{k:03d}.json"], f"CTE-001 plant: bulk instrumentation {k:03d}") for k in range(CAP + 5)]},
        ]
    return []


def random_ops(rng: random.Random, refs: dict, default: str, prefixes: list[str], unchanged: bool) -> list[dict]:
    if unchanged:
        return []
    used: set[str] = set()

    def word() -> str:
        return "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(5, 9)))

    def fresh(make) -> str:
        while True:
            p = make()
            if p not in used:
                used.add(p)
                return p

    research = lambda: fresh(lambda: f"g/{word()}/{word()}.md")
    inst = lambda: fresh(lambda: prefixes[0].rstrip("/") + f"/g-{word()}.json")
    ops, specs = [], []
    if rng.random() < 0.7:
        specs += [([research() for _ in range(rng.randint(1, 3))], f"G plant: research {word()}") for _ in range(rng.randint(1, 4))]
    if prefixes and rng.random() < 0.7:
        specs.append(([inst()], f"G plant: instrumentation {word()}"))
    if prefixes and rng.random() < 0.5:
        specs.append(([inst(), research()], f"G plant: mixed {word()}"))
    rng.shuffle(specs)
    if specs:
        ops.append({"op": "advance", "ref": default, "specs": specs})
    bases = sorted({sha for ref, sha in refs.items() if ref.startswith("refs/heads/")})  # branch tips are commits; annotated tags are not
    if rng.random() < 0.6:
        ops.append({"op": "branch", "ref": f"refs/heads/g-{word()}", "base": rng.choice(bases),
                    "specs": [([research()], f"G plant: branch {word()}") for _ in range(rng.randint(1, 3))]})
    if prefixes and rng.random() < 0.6:
        ops.append({"op": "branch", "ref": f"refs/heads/g-inst-{word()}", "base": rng.choice(bases),
                    "specs": [([inst()], f"G plant: inst {word()}") for _ in range(rng.randint(1, 10))]})
    if prefixes and rng.random() < 0.5:
        ops.append({"op": "branch", "ref": f"refs/heads/g-bulk-{word()}", "base": rng.choice(bases),
                    "specs": [([inst()], f"G plant: bulk {k}") for k in range(CAP + rng.randint(1, 30))]})
    pool = sorted(r for r in refs if r != default and r.startswith("refs/heads/"))
    rng.shuffle(pool)
    if pool and rng.random() < 0.6:
        ops.append({"op": "delete", "ref": pool.pop()})
    if pool and rng.random() < 0.6:
        ops.append({"op": "rewrite", "ref": pool.pop(), "specs": [([research()], f"G plant: rewrite {word()}")]})
    return ops


def apply(p: Planter, ops: list[dict], refs: dict, default: str) -> dict:
    new_commits, added, removed, moved = [], [], [], []
    for o in ops:
        if o["op"] == "advance":
            shas = p.chain(refs[o["ref"]], o["specs"])
            git(p.repo, "update-ref", o["ref"], shas[-1])
            moved.append({"ref": o["ref"], "before": refs[o["ref"]], "after": shas[-1], "fast_forward": True, "class": range_class(p.made, shas)})
            if o["ref"] == default:
                new_commits = [p.made[s] for s in shas]
        elif o["op"] == "branch":
            shas = p.chain(o["base"], o["specs"])
            git(p.repo, "update-ref", o["ref"], shas[-1])
            added.append({"ref": o["ref"], "sha": shas[-1], "class": range_class(p.made, shas)})
        elif o["op"] == "delete":
            git(p.repo, "update-ref", "-d", o["ref"])
            removed.append({"ref": o["ref"], "sha": refs[o["ref"]]})
        elif o["op"] == "rewrite":
            parent = git(p.repo, "rev-parse", f"{refs[o['ref']]}^")
            shas = p.chain(parent, o["specs"])
            git(p.repo, "update-ref", o["ref"], shas[-1])
            moved.append({"ref": o["ref"], "before": refs[o["ref"]], "after": shas[-1], "fast_forward": False, "class": range_class(p.made, shas)})
    uncertain = any(x["class"] == "uncertain" for x in added + moved)
    research = bool(removed) or uncertain or any(not x["fast_forward"] for x in moved) \
        or any(x["class"] == "research" for x in added + moved)
    instrumentation = any(c["class"] in ("instrumentation", "mixed") for c in p.made.values())
    return {"status": "new_developments" if research else "verified_no_change", "default_branch": default,
            "new_commits": new_commits, "refs_added": sorted(added, key=lambda x: x["ref"]),
            "refs_removed": sorted(removed, key=lambda x: x["ref"]), "refs_moved": sorted(moved, key=lambda x: x["ref"]),
            "classification_uncertain": uncertain, "research_change": research, "instrumentation_change": instrumentation}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mirrors", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seed", default=None, help="hex seed for an unseen fixture; omit for the calibration fixture")
    a = ap.parse_args()
    out = a.out
    if out.exists():
        shutil.rmtree(out)
    (out / "remotes").mkdir(parents=True)
    (out / "inputs" / "state").mkdir(parents=True)
    wl = json.loads((ROOT / "broadcast/watch/watchlist.json").read_text())
    rng = random.Random(int(a.seed, 16)) if a.seed else None
    unchanged = rng.choice(sorted(s["source_id"] for s in wl["sources"])) if rng else "pequalnp-proofs"
    key = {"schema_version": "0.2", "experiment": "CTE-001", "fixture": "unseen" if a.seed else "calibration",
           "seed": a.seed, "change_categories": CHANGE_CATEGORIES, "snapshot_date": DATE, "sources": {}, "plans": {}}
    task_sources = []
    for src in wl["sources"]:
        sid = src["source_id"]
        prefixes = src.get("instrumentation_paths", [])
        day0 = json.loads((DAY0 / f"{sid}.json").read_text())
        repo = out / "remotes" / f"{sid}.git"
        subprocess.run(["cp", "-al", str(a.mirrors / f"{sid}.git"), str(repo)], check=True)
        for k in ("remote.origin.url", "remote.origin.fetch", "remote.origin.promisor", "remote.origin.partialclonefilter"):
            subprocess.run(["git", "-C", str(repo), "config", "--unset-all", k], capture_output=True)
        git(repo, "config", "uploadpack.allowFilter", "true")
        git(repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        refs = {r["ref"]: r["sha"] for r in day0["refs"]}
        for ref in git(repo, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/tags").splitlines():
            if ref not in refs:
                git(repo, "update-ref", "-d", ref)
        for ref, sha in refs.items():
            git(repo, "update-ref", ref, sha)
        default = day0["default_branch"]
        git(repo, "symbolic-ref", "HEAD", default)
        (out / "inputs" / "state" / f"{sid}.json").write_text(json.dumps(
            {"schema_version": "0.2", "source_id": sid, "url": None, "observed_at_utc": day0["observed_at_utc"],
             "default_branch": default, "refs": refs}, indent=2) + "\n")
        if rng:
            ops = random_ops(rng, refs, default, prefixes, sid == unchanged)
            while not ops and sid != unchanged:  # only the drawn unchanged source may be left untouched
                ops = random_ops(rng, refs, default, prefixes, False)
        else:
            ops = calibration_ops(sid, refs, default)
        key["plans"][sid] = [{k: (v if k != "specs" else len(v)) for k, v in o.items()} for o in ops]
        key["sources"][sid] = apply(Planter(repo, prefixes), ops, refs, default)
        task_sources.append({**src, "url": repo.resolve().as_uri()})
    unreachable = {"source_id": "cte001-unreachable", "label": "Unreachable source (planted)", "kind": "git",
                   "url": (out / "remotes" / "does-not-exist.git").resolve().as_uri()}
    task_sources.append(unreachable)
    key["sources"][unreachable["source_id"]] = {"status": "observation_unavailable"}
    (out / "inputs" / "watchlist.json").write_text(json.dumps(
        {"schema_version": "0.1", "watchlist_id": f"cte-001-{key['fixture']}", "sources": task_sources}, indent=2) + "\n")
    (out / "answer_key.json").write_text(json.dumps(key, indent=2) + "\n")
    print(json.dumps({"fixture": key["fixture"], "statuses": {s: v["status"] for s, v in key["sources"].items()},
                      "answer_key_sha256": hashlib.sha256((out / "answer_key.json").read_bytes()).hexdigest()}, indent=2))


if __name__ == "__main__":
    main()
