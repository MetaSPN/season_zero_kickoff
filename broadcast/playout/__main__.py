import argparse
import json
import os
import sys
from pathlib import Path

from .playout import run


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="metaspn-playout")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--sheet", type=Path, required=True)
    r.add_argument("--assets", type=Path, required=True)
    r.add_argument("--log", type=Path, required=True)
    g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--sink-env", help="name of the environment variable holding the RTMP URL with its key")
    g.add_argument("--sink-file", type=Path, help="write MPEG-TS files instead (private checks)")
    r.add_argument("--passes", type=int)
    r.add_argument("--max-segments", type=int)
    r.add_argument("--allow-unapproved", action="store_true", help="private checks only; never on the public stream")
    r.add_argument("--kill-sender-after", type=float, help="soak test: kill the sender once after N seconds")
    r.add_argument("--root", type=Path, default=Path("."))
    x = ap.parse_args(argv)
    url = None
    if x.sink_env:
        url = os.environ.get(x.sink_env)
        if not url:
            ap.error(f"environment variable {x.sink_env} is not set")
    summary = run(x.root, x.sheet, x.assets, x.log, sink_url=url, sink_file=x.sink_file,
                  sink_label=f"env:{x.sink_env}" if x.sink_env else f"file:{x.sink_file}",
                  passes=x.passes, max_segments=x.max_segments, allow_unapproved=x.allow_unapproved,
                  kill_sender_after_s=x.kill_sender_after)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
