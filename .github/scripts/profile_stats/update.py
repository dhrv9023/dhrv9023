#!/usr/bin/env python3
"""Update the four compact statistics SVGs AND the generated regions of README.md from live GitHub data.

  python .github/scripts/profile_stats/update.py                 # normal (Action) run
  ... --dry-run                                                   # render in memory, report, write nothing
  ... --from-snapshot .github/data/static-fallback/github-snapshot-2026-12-15.json   # restore static fallback
  ... --root DIR --today YYYY-MM-DD --login NAME

Behaviour guarantees
  * Everything is fetched, validated, rendered and checked IN MEMORY first (images and README). Any failure
    (network, validation, malformed/missing README markers) -> exit 1 and NOTHING is written.
  * Only the text between the README's `<!-- stats:NAME:start/end -->` markers can change; the rest of the
    README is preserved byte for byte (asserted before writing).
  * If nothing a visitor can see has changed (dates ignored) -> exit 0, nothing written, no commit.
  * Files are written as temp files first and swapped in together.
  * The token is read from the GITHUB_TOKEN environment variable only and is never printed.
Exit codes: 0 ok/no change, 1 failure, 2 bad usage.
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from profile_stats import readme_sync, render, sources, validate as V  # noqa: E402
from profile_stats.svgkit import b64  # noqa: E402

DEFAULT_LOGIN = "dhrv9023"
DATA_FILE = os.path.join("assets", "stats", "data.json")
DATE_RE = re.compile(r"\b\d{1,2} [A-Z][a-z]+ \d{4}\b")


def log(msg):
    print(msg, flush=True)


def visible_signature(text):
    """The text with every calendar date blanked: equal signatures = nothing visible changed except date labels."""
    return DATE_RE.sub("<DATE>", text)


def read(path):
    """Read text WITHOUT newline translation (so CRLF/LF are preserved exactly). None if missing."""
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except FileNotFoundError:
        return None


def stage_and_swap(targets):
    """Write every target to a temp file beside it, then os.replace them all. If any temp write fails, nothing is replaced."""
    temps = []
    try:
        for path, text in targets.items():
            os.makedirs(os.path.dirname(path), exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
            temps.append((tmp, path))
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                f.write(text)
    except OSError:
        for tmp, _ in temps:
            try: os.remove(tmp)
            except OSError: pass
        raise
    for tmp, path in temps:
        os.replace(tmp, path)


def gha_output(name, value):
    p = os.environ.get("GITHUB_OUTPUT")
    if p:
        with open(p, "a", encoding="utf-8") as f:
            f.write(f"{name}={value}\n")


def gha_summary(lines):
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")


def run(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
    ap.add_argument("--login", default=DEFAULT_LOGIN)
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD, UTC); for tests")
    ap.add_argument("--from-snapshot", metavar="JSON", help="render from a saved snapshot instead of fetching (restores the static fallback)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="write even if nothing visible changed")
    a = ap.parse_args(argv)
    if not V.LOGIN_RE.match(a.login):
        log(f"::error::invalid login {a.login!r}"); return 2
    try:
        today = datetime.date.fromisoformat(a.today) if a.today else datetime.datetime.now(datetime.timezone.utc).date()
    except ValueError:
        log("::error::--today must be YYYY-MM-DD"); return 2
    root = os.path.abspath(a.root)
    portrait = os.path.join(root, "assets", "character", "expression-calm.jpg")
    data_path = os.path.join(root, DATA_FILE)
    readme_path = os.path.join(root, "README.md")

    try:
        if a.from_snapshot:
            with open(a.from_snapshot, encoding="utf-8") as f:
                data = json.load(f)
            snap_day = datetime.date.fromisoformat(data["snapshot_date"])
            V.validate({**data, "repo_count_listed": data["user"]["public_repos"]}, a.login, snap_day)
            a.force = True
            log(f"restoring static fallback from {a.from_snapshot}")
        else:
            token = os.environ.get("GITHUB_TOKEN") or None
            log(f"fetching public data for {a.login} (token {'present' if token else 'absent'}; date {today})")
            data = sources.collect(a.login, today, token, log)
            prev = None
            try:
                pd = json.loads(read(data_path) or "null")
                if pd:
                    prev = sum(d["count"] for d in pd["calendar"] if d["date"].startswith(str(today.year)))
            except (ValueError, KeyError, TypeError):
                prev = None
            V.validate(data, a.login, today, prev)
        files, m = render.render_all(data, b64(portrait))
        readme_old = read(readme_path)
        if readme_old is None:
            raise readme_sync.ReadmeSyncError([f"README.md not found at {readme_path}"])
        readme_new = readme_sync.sync(readme_old, data, m)      # validates markers; asserts outside-region bytes unchanged
    except (sources.FetchError, V.ValidationError, readme_sync.ReadmeSyncError, OSError, KeyError, ValueError) as e:
        kind = getattr(e, "kind", type(e).__name__)
        detail = "; ".join(e.problems) if isinstance(e, (V.ValidationError, readme_sync.ReadmeSyncError)) else str(e)
        log(f"::error::stats update failed ({kind}): {detail}")
        log("nothing was written; the previously published images and README remain in place")
        gha_output("changed", "false")
        return 1

    targets = {os.path.join(root, "assets", rel): svg for rel, svg in files.items()}
    targets[readme_path] = readme_new
    changed = [os.path.relpath(p, root).replace(os.sep, "/") for p, t in targets.items()
               if a.force or visible_signature(t) != visible_signature(read(p) or "")]
    summary = [f"### Profile statistics ({data.get('mode', 'static')})",
               f"- as of **{m['label']}**, source **{data.get('source', 'snapshot')}**",
               f"- repos {data['user']['public_repos']}, stars {data['stars']}, followers {data['user']['followers']}, following {data['user']['following']}",
               f"- {m['year']} contributions {m['total']} on {m['active']} days; streak {m['cur']} current / {m['best']} longest",
               f"- files needing an update: {', '.join(changed) if changed else 'none (no visible change)'}"]
    for line in summary:
        log(line)
    gha_summary(summary)
    if a.dry_run:
        log("dry run: nothing written"); gha_output("changed", "false"); return 0
    if not changed:
        log("no visible change; nothing written"); gha_output("changed", "false"); return 0
    if not a.from_snapshot:
        data_out = {**data, "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
        targets[data_path] = json.dumps(data_out, indent=1, sort_keys=True) + "\n"
    try:
        stage_and_swap(targets)
    except OSError as e:
        log(f"::error::could not write files ({type(e).__name__}); nothing was replaced")
        gha_output("changed", "false")
        return 1
    log(f"wrote {len(files)} SVGs and the README regions" + ("" if a.from_snapshot else " and assets/stats/data.json"))
    gha_output("changed", "true")
    return 0


if __name__ == "__main__":
    sys.exit(run())
