#!/usr/bin/env python3
"""Check that every `uses: owner/repo@<40-hex>` in the workflows points to a real commit of that repo
(via `git ls-remote`, no API quota, no token). Prints the tag(s) the commit corresponds to.
Network required. Exit 1 if any pin cannot be verified."""
import glob, os, re, subprocess, sys
root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
bad = 0
for wf in sorted(glob.glob(os.path.join(root, ".github", "workflows", "*.yml"))):
    for m in re.finditer(r"uses:\s*([\w.-]+/[\w.-]+)@([0-9a-f]{40})(?:\s*#\s*(\S+))?", open(wf, encoding="utf8").read()):
        repo, sha, comment = m.groups()
        out = subprocess.run(["git", "ls-remote", f"https://github.com/{repo}.git"], capture_output=True, text=True, timeout=90, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}).stdout
        tags = [l.split("\t")[1].replace("refs/tags/", "").replace("^{}", "") for l in out.splitlines() if l.startswith(sha)]
        ok = any(t == comment for t in tags) if comment else bool(tags)
        print(f"{'ok  ' if ok else 'FAIL'} {os.path.basename(wf)}: {repo}@{sha[:10]} -> tags {tags or 'none'} (comment says {comment})")
        bad += 0 if ok else 1
sys.exit(1 if bad else 0)
