"""Pure rendering: statistics data -> the four compact SVGs (480 px wide, every text >= 12 px).

Input `S` (same schema as .github/data/static-fallback/github-snapshot-*.json):
  snapshot_date  'YYYY-MM-DD'  the "as of" day (live runs: today, UTC)
  user           {login, public_repos, followers, following, created_at}
  stars          int          stars across owned, non-fork public repos
  languages      {repo: {language: bytes}}
  calendar       [{date, level 0-4, count}]   all days of the years fetched, sorted
  mode           optional 'live' (set by the Action). Absent = static snapshot wording.
"""
import datetime
from .svgkit import (CREAM, PEACH, ORANGE, SKY, DEEP, PAPER, MID, SERIF, SANS, MONO,
                     svg, text, corner_ticks, plate)

# GitHub's API calls it "Jupyter Notebook"; the frozen Phase 2 snapshot has the spaceless "JupyterNotebook". Accept both.
NOTEBOOKS = {"Jupyter Notebook", "JupyterNotebook"}
EXCLUDED = {"HTML", "CSS"} | NOTEBOOKS   # HTML/CSS excluded from the chart; notebooks reported separately


def metrics(S):
    snap = S["snapshot_date"]
    year = snap[:4]
    cal = S["calendar"]
    past = [d for d in cal if d["date"] <= snap]
    this_year = [d for d in past if d["date"].startswith(year)]
    best = cur = 0
    for d in past:
        cur = cur + 1 if d["count"] > 0 else 0
        best = max(best, cur)
    cs = 0
    for d in reversed(past):
        if d["count"] > 0:
            cs += 1
        elif d["date"] == snap:      # today not over yet: an empty today does not break the streak
            continue
        else:
            break
    tot, nb, nrepo = {}, {}, 0
    for r_, ls in S["languages"].items():
        if any(k not in EXCLUDED for k in ls):
            nrepo += 1
        for k, v in ls.items():
            if k in NOTEBOOKS:
                nb[r_] = v
            elif k not in EXCLUDED:
                tot[k] = tot.get(k, 0) + v
    top = sorted(tot.items(), key=lambda kv: -kv[1])
    items = top[:6] + ([("Other", sum(v for _, v in top[6:]))] if top[6:] else [])
    d = datetime.date.fromisoformat(snap)
    years = sorted({x["date"][:4] for x in past})
    return dict(S=S, snap=snap, year=year, span=years[0] if years[0] == years[-1] else f"{years[0]}\u2013{years[-1]}",
                label=f"{d.day} {d.strftime('%b %Y')}", full_label=f"{d.day} {d.strftime('%B %Y')}", cal=cal, past=past,
                total=sum(x["count"] for x in this_year), active=sum(1 for x in this_year if x["count"] > 0), best=best, cur=cs,
                items=items, allb=sum(tot.values()), nrepo=nrepo, notebooks=nb)


def cframe(ht, label, body, title, desc, defs=""):
    wd = 480
    return svg(wd, ht, plate(wd, ht) + corner_ticks(12, 12, wd - 24, ht - 24, ORANGE, 11, 2)
               + f'<circle cx="34" cy="38" r="5.5" fill="{ORANGE}"/>' + text(48, 43, label, 15, DEEP, SERIF, "700", 3)
               + f'<line x1="28" y1="54" x2="{wd-28}" y2="54" stroke="{SKY}" stroke-width="1.5" opacity="0.8"/>' + body, title, desc, defs)


def render_all(S, portrait_b64):
    """Return ({relative_svg_path: svg_text}, metrics_dict)."""
    m = metrics(S)
    u = S["user"]; snap = m["snap"]; lab = m["label"]; year = m["year"]
    live = S.get("mode") == "live"
    kind = "auto-updated, as of" if live else "static snapshot"
    badge = "Auto-updated" if live else "Static snapshot"
    word, Word = ("updated", "Updated") if live else ("snapshot", "Snapshot")
    out = {}

    # ---- character status
    rows = [("REPOSITORIES", u["public_repos"]), ("STARS", S["stars"]), ("FOLLOWERS", u["followers"]), ("FOLLOWING", u["following"]), ("CONTRIBUTIONS", m["total"]), ("ACTIVE DAYS", m["active"])]
    k = 0.55
    body = (f'<image xlink:href="data:image/jpeg;base64,{portrait_b64}" x="28" y="74" width="{208*k:.1f}" height="{233*k:.1f}" preserveAspectRatio="none"/>'
            f'<rect x="28" y="74" width="{208*k:.1f}" height="{233*k:.1f}" fill="none" stroke="{ORANGE}" stroke-width="2"/>'
            + text(166, 106, "DHRUV", 20, DEEP, SANS, "700", 6) + text(166, 134, "@" + u["login"], 15, DEEP, MONO) + text(166, 168, badge, 13, DEEP, SANS, "600", 0.5)
            + text(166, 188, lab, 15, DEEP, MONO, "700") + text(166, 210, "public data only", 13, DEEP, SANS, "400", 0.3))
    for i, (l, v) in enumerate(rows):
        c, r_ = i % 2, i // 2
        x, y = 28 + c * 218, 222 + r_ * 70
        body += (f'<rect x="{x}" y="{y}" width="206" height="60" rx="10" fill="{PAPER}" opacity="0.6"/><rect x="{x}" y="{y}" width="5" height="60" rx="2.5" fill="{ORANGE if c==0 else SKY}"/>'
                 + text(x + 18, y + 22, l, 12.5, DEEP, SANS, "600", 1.5) + text(x + 18, y + 51, f"{v:,}", 28, DEEP, MONO, "700"))
    desc = f"GitHub profile {u['login']}, {kind} {m['full_label']}: " + ", ".join(f"{l.title()} {v}" for l, v in rows) + f" (contributions are for {year})."
    out["stats/character-status-compact.svg"] = cframe(446, "CHARACTER STATUS", body, "Character status (compact)", desc)

    # ---- streak
    tiles = [("CURRENT", m["cur"], "day" if m["cur"] == 1 else "days", ORANGE), ("LONGEST", m["best"], "days", SKY), (f"TOTAL {year}", m["total"], "contributions", DEEP)]
    body = ""
    for i, (l, v, unit, c) in enumerate(tiles):
        x = 28 + i * 144
        body += (f'<rect x="{x}" y="72" width="136" height="104" rx="10" fill="{PAPER}" opacity="0.6"/><rect x="{x}" y="72" width="136" height="5" rx="2.5" fill="{c}"/>'
                 + text(x + 14, 100, l, 12.5, DEEP, SANS, "600", 1.5) + text(x + 14, 144, f"{v:,}", 38, DEEP, MONO, "700") + text(x + 14, 165, unit, 12.5, DEEP, SANS, "600"))
    body += text(28, 198, f"Streaks counted within {m['span']} \u00b7 {word} {lab}", 12, DEEP, SANS, "400", 0.2, extra=' opacity="0.85"')
    out["stats/streak-compact.svg"] = cframe(216, "STREAK LOG", body, "Contribution streak (compact)", f"Current streak {m['cur']} day(s), longest streak {m['best']} days, {m['total']} contributions in {year}. {Word} {m['full_label']}.")

    # ---- last-26-weeks calendar
    snapd = datetime.date.fromisoformat(snap)
    sun_this = snapd - datetime.timedelta(days=(snapd.weekday() + 1) % 7)
    start = sun_this - datetime.timedelta(days=25 * 7)
    cmap = {d["date"]: d for d in m["cal"]}
    ramp = [PAPER, PEACH, ORANGE, MID, DEEP]
    cells, tot26, act26 = "", 0, 0
    for col in range(26):
        for row in range(7):
            dt = start + datetime.timedelta(days=col * 7 + row)
            x, y = 54 + col * 15, 96 + row * 15
            d = cmap.get(dt.isoformat())
            if dt > snapd or d is None:
                cells += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{PAPER}" opacity="0.3"/>'
            else:
                cells += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{ramp[d["level"]]}"/>'; tot26 += d["count"]; act26 += 1 if d["count"] else 0
    labs, last = "", -9
    for col in range(26):
        wk = start + datetime.timedelta(days=col * 7)
        first = next((wk + datetime.timedelta(days=i) for i in range(7) if (wk + datetime.timedelta(days=i)).day == 1), None)
        if first and col - last >= 3:
            labs += text(54 + col * 15, 88, first.strftime("%b"), 12, DEEP, MONO); last = col
    for rr_, nm in [(1, "M"), (3, "W"), (5, "F")]:
        labs += text(30, 96 + rr_ * 15 + 10, nm, 12, DEEP, MONO)
    leg = text(28, 226, "Less", 12, DEEP, MONO) + "".join(f'<rect x="{64+i*17}" y="216" width="12" height="12" rx="3" fill="{c}"/>' for i, c in enumerate(ramp)) + text(154, 226, "More", 12, DEEP, MONO)
    foot = text(452, 226, f"26 weeks to {lab}", 12, DEEP, SANS, "400", 0.2, "end")
    out["stats/contributions-compact.svg"] = cframe(248, "MISSION CALENDAR", labs + cells + leg + foot, "Contribution calendar, last 26 weeks (compact)", f"GitHub contribution calendar for {u['login']} for the 26 weeks ending {m['full_label']}: {tot26} contributions on {act26} days.")
    m["tot26"], m["act26"] = tot26, act26

    # ---- languages
    cols = [DEEP, ORANGE, SKY, PEACH, MID, "#4F6B82", PAPER]
    items, allb = m["items"], m["allb"]
    x, bar = 28, ""
    for i, (k_, v) in enumerate(items):
        wd = 424 * v / allb
        bar += f'<rect x="{x:.1f}" y="74" width="{max(wd-2,1):.1f}" height="24" rx="6" fill="{cols[i]}" stroke="{DEEP if cols[i]==PAPER else "none"}" stroke-width="0.8"/>'; x += wd
    leg = ""
    for i, (k_, v) in enumerate(items):
        y = 134 + i * 30
        leg += (f'<rect x="28" y="{y-13}" width="16" height="16" rx="4" fill="{cols[i]}" stroke="{DEEP if cols[i]==PAPER else "none"}" stroke-width="0.8"/>'
                + text(54, y, k_, 15, DEEP, SANS, "600") + text(452, y, f"{100*v/allb:.1f}%", 15, DEEP, MONO, "700", 0, "end"))
    foot = text(28, 134 + len(items) * 30 + 14, f"By bytes of code \u00b7 HTML, CSS and notebooks excluded \u00b7 {lab}", 12, DEEP, SANS, "400", 0.2, extra=' opacity="0.85"')
    ht = 134 + len(items) * 30 + 34
    desc = "Language share by bytes: " + ", ".join(f"{k_} {100*v/allb:.1f}%" for k_, v in items) + f". HTML, CSS and Jupyter notebooks excluded. {Word} {m['full_label']}."
    out["stats/languages-compact.svg"] = cframe(ht, "ABILITY DISTRIBUTION", bar + leg + foot, "Programming language distribution (compact)", desc)
    return out, m
