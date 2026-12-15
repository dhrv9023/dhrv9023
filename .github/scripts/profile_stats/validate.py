"""Strict validation of collected data. Nothing is written unless this passes."""
import datetime
import re

LOGIN_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")


class ValidationError(Exception):
    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


def _nonneg_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def validate(data, login, today, previous_total=None):
    p = []
    u = data.get("user", {})
    if str(u.get("login", "")).lower() != login.lower():
        p.append(f"user.login {u.get('login')!r} != expected {login!r}")
    for k in ("public_repos", "followers", "following"):
        if not _nonneg_int(u.get(k)):
            p.append(f"user.{k} is not a non-negative integer: {u.get(k)!r}")
    if not _nonneg_int(data.get("stars")):
        p.append(f"stars is not a non-negative integer: {data.get('stars')!r}")
    if data.get("snapshot_date") != today.isoformat():
        p.append(f"snapshot_date {data.get('snapshot_date')!r} != today {today.isoformat()}")
    listed = data.get("repo_count_listed")
    if listed is not None and listed != u.get("public_repos"):
        p.append(f"repos listed ({listed}) != profile public_repos ({u.get('public_repos')})")

    langs = data.get("languages")
    if not isinstance(langs, dict):
        p.append("languages is not an object")
    else:
        for repo, ls in langs.items():
            if not isinstance(ls, dict) or not all(isinstance(k, str) and _nonneg_int(v) for k, v in ls.items()):
                p.append(f"languages[{repo!r}] is malformed")

    cal = data.get("calendar")
    if not isinstance(cal, list) or not cal:
        p.append("calendar is empty")
    else:
        seen, by_year = set(), {}
        for d in cal:
            try:
                dt = datetime.date.fromisoformat(d["date"])
            except (KeyError, ValueError, TypeError):
                p.append(f"bad calendar date: {d!r}"); continue
            if d["date"] in seen:
                p.append(f"duplicate calendar date {d['date']}")
            seen.add(d["date"])
            if not _nonneg_int(d.get("count")):
                p.append(f"{d['date']}: bad count {d.get('count')!r}")
            if d.get("level") not in (0, 1, 2, 3, 4):
                p.append(f"{d['date']}: bad level {d.get('level')!r}")
            elif _nonneg_int(d.get("count")) and ((d["count"] > 0) != (d["level"] > 0)):
                p.append(f"{d['date']}: count {d['count']} inconsistent with level {d['level']}")
            by_year.setdefault(dt.year, []).append(dt)
        dates = sorted(seen)
        if [d["date"] for d in cal] != dates:
            p.append("calendar is not sorted")
        if today.isoformat() not in seen:
            p.append(f"calendar does not contain today ({today.isoformat()})")
        first_year = min(by_year)
        for y, ds in by_year.items():
            ds.sort()
            if any((b - a).days != 1 for a, b in zip(ds, ds[1:])):
                p.append(f"calendar {y} has gaps")
            if y > first_year and ds[0] != datetime.date(y, 1, 1):
                p.append(f"calendar {y} does not start on 1 January")
        if today.year not in by_year:
            p.append(f"calendar missing current year {today.year}")
        total_now = sum(d["count"] for d in cal if d["date"].startswith(str(today.year)) and _nonneg_int(d.get("count")))
        if previous_total is not None and previous_total >= 20 and total_now < previous_total * 0.5:
            p.append(f"contributions this year dropped from {previous_total} to {total_now}; refusing to publish (likely an API glitch)")
    if p:
        raise ValidationError(p)
    return True
