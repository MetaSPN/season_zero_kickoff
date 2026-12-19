"""One-command CLI for validating ledgers, generating digests, and mutating episode packages."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .digest import build_digest, render_digest_markdown
from .episode import build_episode_package, mutate_episode_package, save_json
from .validate import validate_repository


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="metaspn-newsroom", description="MetaSPN Season 0 offline newsroom CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate chronology, open-questions, hashes, and privacy gates")
    p_val.add_argument("--root", type=Path, default=Path("."))

    p_dig = sub.add_parser("digest", help="Generate deterministic news_digest.json and news_digest.md")
    p_dig.add_argument("--root", type=Path, default=Path("."))
    p_dig.add_argument("--input", dest="inputs", action="append", required=True, type=Path)
    p_dig.add_argument("--digest-id", default=None)
    p_dig.add_argument("--cutoff-utc", default=None)
    p_dig.add_argument("--out-json", type=Path, required=True)
    p_dig.add_argument("--out-md", type=Path, required=True)
    p_dig.add_argument("--out-episode", type=Path, default=None)

    p_mut = sub.add_parser("mutate", help="Create a child show episode package preserving provenance")
    p_mut.add_argument("--parent", type=Path, required=True)
    p_mut.add_argument("--show-id", required=True)
    p_mut.add_argument("--episode-id", required=True)
    p_mut.add_argument("--segments", required=True, help="Comma-separated segment IDs")
    p_mut.add_argument("--change-note", required=True)
    p_mut.add_argument("--attribution", required=True)
    p_mut.add_argument("--locale", default="en-US")
    p_mut.add_argument("--out", type=Path, required=True)

    args = parser.parse_args(argv)

    if args.cmd == "validate":
        report = validate_repository(args.root)
        print(json.dumps(report, indent=2))
        return 0 if report["valid"] else 1

    if args.cmd == "digest":
        digest = build_digest(args.root, args.inputs, digest_id=args.digest_id, cutoff_utc=args.cutoff_utc)
        save_json(args.out_json, digest)
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(render_digest_markdown(digest), encoding="utf-8")
        if args.out_episode is not None:
            pkg = build_episode_package(digest)
            save_json(args.out_episode, pkg)
        print(json.dumps({"digest_id": digest["digest_id"], "digest_sha256": digest["manifest"]["digest_sha256"], "stories": len(digest["stories"])}))
        return 0

    if args.cmd == "mutate":
        parent = json.loads(args.parent.read_text(encoding="utf-8"))
        child = mutate_episode_package(
            parent=parent,
            child_show_id=args.show_id,
            child_episode_id=args.episode_id,
            segment_order=[s.strip() for s in args.segments.split(",") if s.strip()],
            change_note=args.change_note,
            child_attribution=args.attribution,
            locale=args.locale,
        )
        save_json(args.out, child)
        print(json.dumps({"episode_id": child["episode_id"], "parent_episode_id": child["parent_episode_id"]}))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
