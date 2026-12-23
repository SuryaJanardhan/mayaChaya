#!/usr/bin/env python3
"""
Free mobile push notifier via ntfy.sh (zero signup, zero paid keys).
Install the free 'ntfy' app on Android/iOS and subscribe to your private NTFY_TOPIC.
"""
import argparse
import os
import sys
import urllib.request
from pathlib import Path

ENV_FILE = Path.home() / ".config/mayachaya/env"


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main() -> None:
    load_env(ENV_FILE)
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--message", required=True)
    parser.add_argument("--url", default="")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    topic = os.environ.get("NTFY_TOPIC", "").strip()
    server = os.environ.get("NTFY_SERVER", "https://ntfy.sh").rstrip("/")

    if args.dry_run or not topic:
        mode = "DRY_RUN" if args.dry_run else "SKIPPED_NO_NTFY_TOPIC"
        print(f"{mode}: title={args.title!r} message={args.message!r} url={args.url!r}")
        return

    req = urllib.request.Request(
        f"{server}/{topic}",
        data=args.message.encode("utf-8"),
        method="POST",
        headers={
            "Title": args.title,
            "Priority": "default",
            "Tags": "movie_camera,sparkles",
            **({"Click": args.url} if args.url else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"NOTIFY_OK HTTP {resp.status}")


if __name__ == "__main__":
    main()
