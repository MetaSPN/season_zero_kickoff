"""CTE-001 §5: score one arm's observations against the answer key (known by construction).

  python3 research/cycle-ii/cte-001/score.py --key /tmp/cte001/answer_key.json --obs <dir of <source_id>.json>

Any arm (A, B, C) must emit one JSON per source in the watcher's observation schema
(broadcast/watch/README.md). Scoring never compares an arm with the watcher's own earlier output.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def pr(expected: set, got: set) -> dict:
    tp = len(expected & got)
    return {"expected": len(expected), "reported": len(got), "true_positive": tp,
            "precision": round(tp / len(got), 4) if got else (1.0 if not expected else 0.0),
            "recall": round(tp / len(expected), 4) if expected else 1.0}


def score_source(exp: dict, obs: dict | None) -> dict:
    if obs is None:
        return {"present": False, "status_correct": False}
    r: dict = {"present": True, "status_expected": exp["status"], "status_reported": obs.get("status"),
               "status_correct": obs.get("status") == exp["status"]}
    if exp["status"] == "observation_unavailable":
        return r
    ea = {(x["ref"], x["sha"]) for x in exp["refs_added"]}
    ga = {(x.get("ref"), x.get("sha")) for x in obs.get("refs_added", [])}
    r["refs_added"] = pr(ea, ga)
    er = {(x["ref"], x["sha"]) for x in exp["refs_removed"]}
    r["refs_removed"] = pr(er, {(x.get("ref"), x.get("sha")) for x in obs.get("refs_removed", [])})
    em = {(x["ref"], x["before"], x["after"]) for x in exp["refs_moved"]}
    r["refs_moved"] = pr(em, {(x.get("ref"), x.get("before"), x.get("after")) for x in obs.get("refs_moved", [])})
    ec = {c["sha"] for c in exp["new_commits"]}
    gc = {c.get("sha") for c in obs.get("new_commits", [])}
    r["new_commits"] = pr(ec, gc)
    # attribute checks on matched items
    gmap = {c.get("sha"): c for c in obs.get("new_commits", [])}
    checks = {"subject": [0, 0], "paths": [0, 0], "commit_class": [0, 0], "ff_flag": [0, 0], "ref_class": [0, 0]}
    for c in exp["new_commits"]:
        g = gmap.get(c["sha"])
        if g:
            for k, ok in (("subject", g.get("subject") == c["subject"]),
                          ("paths", {(f["status"], f["path"]) for f in g.get("files_changed", [])} == {(f["status"], f["path"]) for f in c["files_changed"]}),
                          ("commit_class", g.get("class") == c["class"])):
                checks[k][0] += ok
                checks[k][1] += 1
    gm = {(x.get("ref"), x.get("after")): x for x in obs.get("refs_moved", [])}
    for x in exp["refs_moved"]:
        g = gm.get((x["ref"], x["after"]))
        if g:
            checks["ff_flag"][0] += g.get("fast_forward") == x["fast_forward"]
            checks["ff_flag"][1] += 1
            checks["ref_class"][0] += g.get("class") == x["class"]
            checks["ref_class"][1] += 1
    gad = {(x.get("ref"), x.get("sha")): x for x in obs.get("refs_added", [])}
    for x in exp["refs_added"]:
        g = gad.get((x["ref"], x["sha"]))
        if g:
            checks["ref_class"][0] += g.get("class") == x["class"]
            checks["ref_class"][1] += 1
    r["attributes"] = {k: {"correct": v[0], "checked": v[1]} for k, v in checks.items()}
    r["uncertainty_flag_correct"] = bool(obs.get("classification_uncertain", False)) == exp["classification_uncertain"]
    for flag in ("research_change", "instrumentation_change"):
        if flag in exp:
            r[f"{flag}_flag_correct"] = bool(obs.get(flag, False)) == exp[flag]
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--obs", type=Path, required=True)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    key = json.loads(a.key.read_text())
    res = {}
    for sid, exp in key["sources"].items():
        f = a.obs / f"{sid}.json"
        res[sid] = score_source(exp, json.loads(f.read_text()) if f.exists() else None)
    all_ok = all(v.get("status_correct") for v in res.values())
    items = [v[k] for v in res.values() for k in ("refs_added", "refs_removed", "refs_moved", "new_commits") if k in v]
    attrs = [x for v in res.values() for x in v.get("attributes", {}).values()]
    summary = {"sources": len(res), "status_correct": sum(v.get("status_correct", False) for v in res.values()),
               "set_items_expected": sum(i["expected"] for i in items), "set_items_true_positive": sum(i["true_positive"] for i in items),
               "set_items_reported": sum(i["reported"] for i in items),
               "attributes_correct": sum(x["correct"] for x in attrs), "attributes_checked": sum(x["checked"] for x in attrs),
               "uncertainty_flags_correct": sum(v.get("uncertainty_flag_correct", True) for v in res.values() if v.get("present")),
               "change_flags_correct": sum(bool(v[f]) for v in res.values() for f in ("research_change_flag_correct", "instrumentation_change_flag_correct") if f in v),
               "change_flags_checked": sum(f in v for v in res.values() for f in ("research_change_flag_correct", "instrumentation_change_flag_correct")),
               "perfect": all_ok and all(i["precision"] == 1 and i["recall"] == 1 for i in items) and all(x["correct"] == x["checked"] for x in attrs) and all(v.get(f, True) for v in res.values() for f in ("uncertainty_flag_correct", "research_change_flag_correct", "instrumentation_change_flag_correct"))}
    out = {"summary": summary, "per_source": res}
    text = json.dumps(out, indent=2)
    if a.out:
        a.out.write_text(text + "\n")
    print(text if not a.out else json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
