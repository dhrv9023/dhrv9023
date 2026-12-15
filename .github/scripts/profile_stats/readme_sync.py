"""Option B: keep the README's generated figures in sync, touching ONLY the marked regions.

Five regions inside Chapter 05, each wrapped in a whole-line comment pair:
    <!-- stats:NAME:start -->   ...generated content...   <!-- stats:NAME:end -->
NAME is one of, in this document order: banner, metrics, calendar, streak, languages.

Guarantees
  * Strict marker validation first: exactly 5 well-formed pairs, right names, right order, no nesting,
    start before end, no near-miss typos, consistent line endings. Any problem -> ReadmeSyncError
    (listing every problem) and nothing is returned for writing.
  * Only text strictly between a start-marker line and its end-marker line is replaced.
  * After replacement the text outside the regions is asserted identical to the original (byte-for-byte),
    in the file's own line-ending style (LF or CRLF).
"""
import re

NAMES = ("banner", "metrics", "calendar", "streak", "languages")
MARKER_RE = re.compile(r"^<!-- stats:(banner|metrics|calendar|streak|languages):(start|end) -->$")
LOOSE_RE = re.compile(r"stats:", re.I)      # any line mentioning "stats:" inside a comment must be an exact marker

STATIC_BANNER = "> **Static snapshot, {full}.** These figures were captured once and are not live, so they will drift until they are refreshed."
LIVE_BANNER = ("> **Automatically updated statistics.** Last updated {full} from public GitHub data by a scheduled workflow. "
               "Figures cover public activity only.")


class ReadmeSyncError(Exception):
    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


# ------------------------------------------------------------------ line endings
def split_eol(text):
    """Return (normalised_LF_text, eol). Mixed endings are rejected so bytes can be restored exactly."""
    crlf, lf = text.count("\r\n"), text.count("\n") - text.count("\r\n")
    if text.count("\r") != crlf:
        raise ReadmeSyncError(["README contains stray carriage returns"])
    if crlf and lf:
        raise ReadmeSyncError([f"README has mixed line endings ({crlf} CRLF, {lf} LF)"])
    return (text.replace("\r\n", "\n"), "\r\n") if crlf else (text, "\n")


# ------------------------------------------------------------------ parsing / validation
def parse(text):
    """Validate markers in LF-normalised text. Returns [(name, content_start, content_end), ...] in document order."""
    problems, found = [], []
    pos = 0
    for ln, line in enumerate(text.split("\n"), 1):
        m = MARKER_RE.match(line)
        if m:
            found.append((m.group(1), m.group(2), pos, pos + len(line) + 1, ln))
        elif "<!--" in line and LOOSE_RE.search(line):
            problems.append(f"line {ln}: malformed stats marker {line.strip()[:70]!r}")
        pos += len(line) + 1
    by = {n: {"start": [], "end": []} for n in NAMES}
    for n, kind, a, b, ln in found:
        by[n][kind].append((a, b, ln))
    regions = []
    for n in NAMES:
        s, e = by[n]["start"], by[n]["end"]
        if len(s) > 1 or len(e) > 1:
            problems.append(f"marker pair {n!r} is duplicated (start x{len(s)}, end x{len(e)})")
        elif not s or not e:
            problems.append(f"marker {n!r} is missing its {'start' if not s else 'end'} marker")
        elif s[0][0] > e[0][0]:
            problems.append(f"marker {n!r} is reversed (end on line {e[0][2]} before start on line {s[0][2]})")
        else:
            regions.append((n, s[0][1], e[0][0]))
    if not problems:
        regions.sort(key=lambda r: r[1])
        if [r[0] for r in regions] != list(NAMES):
            problems.append(f"markers are out of order: found {[r[0] for r in regions]}, expected {list(NAMES)}")
        for (n1, _, e1), (n2, s2, _) in zip(regions, regions[1:]):
            if s2 < e1:
                problems.append(f"regions {n1!r} and {n2!r} overlap")
        for n, a, b in regions:                      # no other marker line may sit inside a region's content
            for n2, kind, ma, mb, ln in found:
                if n2 != n and a <= ma < b:
                    problems.append(f"marker {n2!r}:{kind} (line {ln}) is nested inside region {n!r}")
    if problems:
        raise ReadmeSyncError(problems)
    return regions


def outside(text):
    """The text with every region's content removed (marker lines kept). LF-normalised input."""
    out, last = [], 0
    for _, a, b in parse(text):
        out.append(text[last:a]); last = b
    out.append(text[last:])
    return "".join(out)


# ------------------------------------------------------------------ content generation
def _n(v):
    return f"{v:,}"


def _plural(v, one, many):
    return f"{_n(v)} {one if v == 1 else many}"


def _pct(v, total):
    return f"{100 * v / total:.1f}%"


def _img(name, alt):
    return f'<div align="center">\n\n<img src="assets/stats/{name}-compact.svg" width="480" alt="{alt}">\n\n</div>\n\n'


def _date(iso):
    import datetime
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def generate(S, m):
    """Return {region name: content}. `S` = stats data, `m` = render.render_all metrics (needs tot26/act26)."""
    u, year, full = S["user"], m["year"], m["full_label"]
    live = S.get("mode") == "live"
    items, allb = m["items"], m["allb"]
    out = {}
    out["banner"] = (LIVE_BANNER if live else STATIC_BANNER).format(full=full) + "\n\n"

    out["metrics"] = (
        _img("character-status",
             f"Character status as of {full}: {_plural(u['public_repos'], 'repository', 'repositories')}, {_plural(S['stars'], 'star', 'stars')}, "
             f"{_plural(u['followers'], 'follower', 'followers')}, {_n(u['following'])} following, {_plural(m['total'], 'contribution', 'contributions')} in {year}, "
             f"{_plural(m['active'], 'active day', 'active days')}.")
        + "| Metric | Value |\n|---|---|\n"
        + f"| Public repositories | {_n(u['public_repos'])} |\n| Stars received | {_n(S['stars'])} |\n"
        + f"| Followers / following | {_n(u['followers'])} / {_n(u['following'])} |\n| Contributions in {year} | {_n(m['total'])} |\n"
        + f"| Active contribution days in {year} | {_n(m['active'])} |\n\n")

    out["calendar"] = (
        _img("contributions",
             f"Contribution calendar for the 26 weeks ending {full}: {_plural(m['tot26'], 'contribution', 'contributions')} on {_plural(m['act26'], 'day', 'days')}.")
        + f"The last 26 weeks hold {_plural(m['tot26'], 'contribution', 'contributions')} on {_plural(m['act26'], 'day', 'days')}. "
          f"Across all of {year} the total is {_plural(m['total'], 'contribution', 'contributions')} on {_plural(m['active'], 'day', 'days')}.\n\n")

    scope = f"within {m['span']} only" if "\u2013" not in m["span"] else f"across {m['span']}"
    out["streak"] = (
        _img("streak",
             f"Streaks as of {full}: current streak {_plural(m['cur'], 'day', 'days')}, longest streak {_plural(m['best'], 'day', 'days')}, "
             f"{_plural(m['total'], 'contribution', 'contributions')} in {year}.")
        + f"Current streak: **{_plural(m['cur'], 'day', 'days')}**. Longest streak: **{_plural(m['best'], 'day', 'days')}**. "
          f"Both are counted {scope}, and the account was created on {_date(u['created_at'])}.\n\n")

    alt_items = ", ".join(f"{('other' if k == 'Other' else k)} {_pct(v, allb)}" for k, v in items)
    rows = "".join(f"| {k} | {_pct(v, allb)} |\n" for k, v in items[:4])
    rest = items[4:]
    if rest:
        names = [k for k, _ in rest if k != "Other"] + (["other"] if any(k == "Other" for k, _ in rest) else [])
        rows += f"| {', '.join(names)} | {_pct(sum(v for _, v in rest), allb)} combined |\n"
    nb = m["notebooks"]
    if nb:
        repos = ", ".join(f"`{r}`" for r in sorted(nb))
        where = f"one repository ({repos})" if len(nb) == 1 else f"{len(nb)} repositories ({repos})"
        nb_line = f"**Jupyter Notebook is reported separately:** {_n(sum(nb.values()))} bytes in {where}.\n\n"
    else:
        nb_line = "**Jupyter Notebook is reported separately:** none found in my public repositories.\n\n"
    out["languages"] = (_img("languages", f"Language share by bytes of code: {alt_items}.")
                        + "| Language | Share |\n|---|---|\n" + rows + "\n" + nb_line)
    return out


# ------------------------------------------------------------------ apply
def sync(readme_text, S, m):
    """Return the README text with the five regions regenerated. Raises ReadmeSyncError; never returns partial output."""
    text, eol = split_eol(readme_text)
    regions = parse(text)
    content = generate(S, m)
    new, last = [], 0
    for name, a, b in regions:
        new.append(text[last:a]); new.append(content[name]); last = b
    new.append(text[last:])
    new = "".join(new)
    if outside(new) != outside(text):                       # self-check: nothing outside the regions moved
        raise ReadmeSyncError(["internal check failed: text outside the generated regions would change"])
    return new.replace("\n", eol) if eol == "\r\n" else new
