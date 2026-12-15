#!/usr/bin/env python3
"""Exit 0 only if README text OUTSIDE the generated marker regions is identical between two files.
Used by commit_if_changed.sh as a last guard before the README is committed.
  python check_readme.py --old FILE --new FILE
Both files must contain valid stats markers. Line-ending style may differ (LF vs CRLF)."""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from profile_stats import readme_sync as R  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True); ap.add_argument("--new", required=True)
    a = ap.parse_args(argv)
    try:
        texts = []
        for p in (a.old, a.new):
            with open(p, encoding="utf-8", newline="") as f:
                raw = f.read()
            texts.append(R.outside(R.split_eol(raw)[0]))
    except (R.ReadmeSyncError, OSError) as e:
        print(f"README check failed: {e}", file=sys.stderr); return 1
    if texts[0] != texts[1]:
        print("README differs outside the generated marker regions", file=sys.stderr); return 1
    print("README differs only inside the generated marker regions (or not at all)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
