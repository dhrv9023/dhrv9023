# Profile statistics automation

Keeps the four statistics images under `assets/stats/` **and the generated parts of `README.md`** up to date from public GitHub data.
Workflow: [`.github/workflows/update-stats.yml`](../workflows/update-stats.yml). Everything it needs is inside `README.md`, `assets/` and `.github/`.

## What runs
| When | What |
|---|---|
| Daily at 03:17 UTC, or manually (Actions tab → *Update profile statistics* → *Run workflow*) | `profile_stats/update.py` then `commit_if_changed.sh` |

1. **Fetch** (stdlib only, no `pip install`): profile counts, owned public repos, per-repo language bytes via the REST API; the contribution calendar via GraphQL with the built-in token, falling back to the public calendar page if GraphQL is refused. The source used is recorded in `assets/stats/data.json`.
2. **Validate** strictly (login, counts, contiguous calendar, level/count consistency, GitHub's own total, repo-count cross-check, refuses an implausible drop to zero).
3. **Render** the four SVGs **and the README regions** in memory.
4. **Check the README markers** (below). Any problem aborts the whole run before anything is written.
5. **Compare** with what is committed, ignoring date labels. Nothing visible changed → nothing written, nothing committed.
6. **Write** all files together (temp files, then swap), then **commit** only `assets/stats/**` and `README.md`, rebasing and retrying the push if the branch moved.

## README markers (Option B)
Five invisible comment pairs in Chapter 05 delimit the only text the automation may change:
`banner`, `metrics`, `calendar`, `streak`, `languages`, each as a whole line `<!-- stats:NAME:start -->` … `<!-- stats:NAME:end -->`, in that order.
They wrap: the banner line · the status image + metric table · the calendar image + sentence · the streak image + sentence · the language image + share table + notebook line. Image `alt` text is generated with them.

* Missing, duplicated, reversed, misordered, overlapping or malformed markers (or mixed line endings) → clean failure, **no file is written**.
* Everything outside the regions is preserved byte for byte (asserted in code; `check_readme.py` re-checks it before the commit).
* **Edit README text freely outside the markers. Do not edit inside them; the next run overwrites it.**
* Not automated (edit by hand if the facts change): the sentence under the metric table, the "How these numbers were measured" block (it mentions "14 of my 18 repositories" and a capture date).

## Permissions and secrets
* Built-in `GITHUB_TOKEN` only. No personal access token, no other secret, no paid service.
* Workflow-level `contents: read`; the single job has `contents: write`. Nothing else.
* Only third-party action: `actions/checkout`, pinned to a commit SHA (`python .github/scripts/verify_pins.py` re-checks the pin).
* The token goes only to `api.github.com` in an `Authorization` header: never in a URL, never to github.com pages, never printed.
* Does not run on forks. Commits made with `GITHUB_TOKEN` do not retrigger workflows (no loop).

## Failure behaviour and fallback
* Any fetch/validation/marker failure → the step exits 1 with an `::error::` annotation, **nothing is written**, the previous images and README stay live.
* The frozen original static snapshot and its four SVGs live in `.github/data/static-fallback/`. Restore the static images **and the static README banner/figures** any time:
  `python .github/scripts/profile_stats/update.py --from-snapshot .github/data/static-fallback/github-snapshot-2026-12-15.json`
  (test-enforced: byte-identical to the frozen SVGs and to the original README text).

## Run it yourself
```
python .github/scripts/profile_stats/update.py --dry-run          # fetch + validate + render, write nothing
python .github/scripts/profile_stats/update.py                    # real run (uses GITHUB_TOKEN if set, else public endpoints)
python -m unittest discover -s .github/scripts/tests              # offline tests (workflow tests need PyYAML and skip without it)
python .github/scripts/verify_pins.py                             # confirms the action pin (network)
```
Unauthenticated REST is limited to 60 requests/hour; one run uses about 20.

## Known limits
* Counts are **public** data only (the built-in token cannot see private contributions).
* Scheduled workflows can be paused by GitHub after long repository inactivity; run it manually or re-enable it.
* The bot push fails if the default branch requires pull requests.
* Streaks are counted from the account's first year in the data fetched.
