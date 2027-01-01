import argparse
import json
import sys
from pathlib import Path

from .runsheet import canonical_digest, fill, load_catalog, validate


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-runsheet")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("sheet", type=Path)
    v.add_argument("--require-approval", action="store_true")
    f = sub.add_parser("fill")
    f.add_argument("--date", required=True)
    f.add_argument("--title", required=True)
    f.add_argument("--rotation", nargs="+", required=True, help="full sha256 digests, in play order")
    f.add_argument("--fallback")
    f.add_argument("--sheet-id")
    f.add_argument("--out", type=Path, required=True)
    d = sub.add_parser("digest")
    d.add_argument("sheet", type=Path)
    for p in (v, f, d):
        p.add_argument("--root", type=Path, default=Path("."))
    x = ap.parse_args(argv)
    if x.cmd == "digest":
        print(canonical_digest(json.loads(x.sheet.read_text())))
        return 0
    cat = load_catalog(x.root)
    if x.cmd == "fill":
        sheet = fill(x.date, x.title, x.rotation, cat, x.fallback, x.sheet_id)
        x.out.write_text(json.dumps(sheet, indent=2, ensure_ascii=False) + "\n")
        print(f"wrote {x.out} ({len(sheet['segments'])} segments)")
        return 0
    report = validate(json.loads(x.sheet.read_text()), cat, x.require_approval)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
