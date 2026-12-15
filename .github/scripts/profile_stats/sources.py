"""GitHub data sources: REST (profile, repos, languages) and the contribution calendar
(GraphQL with the built-in token, falling back to the public calendar page).

Security: the token is only ever sent to api.github.com in an Authorization header. It is never
put in a URL, never sent to github.com HTML pages, and never included in an exception message.
"""
import datetime
import json
import re
import time
import urllib.error
import urllib.request

API = "https://api.github.com"
WEB = "https://github.com"
UA = "profile-stats-updater"
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

# injectable for tests
_urlopen = urllib.request.urlopen
_sleep = time.sleep


class FetchError(Exception):
    """A fetch failed. `kind` is one of: network, rate_limit, auth, http, data."""
    def __init__(self, msg, kind="http"):
        super().__init__(msg)
        self.kind = kind


def _request(url, token=None, body=None, accept="application/vnd.github+json", retries=3, timeout=30):
    """Return (parsed_body_bytes, headers). Retries only 5xx / network errors, with backoff."""
    headers = {"User-Agent": UA, "Accept": accept}
    if token and url.startswith(API):          # never send the token anywhere else
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with _urlopen(req, timeout=timeout) as r:
                return r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            if e.code in (401,):
                raise FetchError(f"HTTP 401 from {url.split('?')[0]}", "auth") from None
            if e.code == 403 or e.code == 429:
                h = {k.lower(): v for k, v in (e.headers or {}).items()}
                if h.get("x-ratelimit-remaining") == "0" or e.code == 429:
                    raise FetchError(f"rate limited by {url.split('?')[0]} (resets {h.get('x-ratelimit-reset', '?')})", "rate_limit") from None
                raise FetchError(f"HTTP 403 from {url.split('?')[0]}", "auth") from None
            if 500 <= e.code < 600 and attempt < retries:
                last = f"HTTP {e.code}"
            else:
                raise FetchError(f"HTTP {e.code} from {url.split('?')[0]}", "http") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt >= retries:
                raise FetchError(f"network error for {url.split('?')[0]}: {type(e).__name__}", "network") from None
            last = type(e).__name__
        _sleep(2 ** (attempt + 1))
    raise FetchError(f"gave up after {retries + 1} attempts ({last})", "network")


def get_json(path, token=None):
    raw, hdr = _request(API + path, token)
    try:
        return json.loads(raw)
    except ValueError:
        raise FetchError(f"invalid JSON from {path}", "data") from None


def paginate(path, token=None, per_page=100, max_pages=20):
    out = []
    sep = "&" if "?" in path else "?"
    for page in range(1, max_pages + 1):
        chunk = get_json(f"{path}{sep}per_page={per_page}&page={page}", token)
        if not isinstance(chunk, list):
            raise FetchError(f"expected a list from {path}", "data")
        out.extend(chunk)
        if len(chunk) < per_page:
            return out
    raise FetchError(f"too many pages from {path}", "data")


# ---------------------------------------------------------------------------- REST
def fetch_profile(login, token=None):
    u = get_json(f"/users/{login}", token)
    try:
        return {"login": u["login"], "public_repos": int(u["public_repos"]), "followers": int(u["followers"]),
                "following": int(u["following"]), "created_at": u["created_at"][:10]}
    except (KeyError, TypeError, ValueError):
        raise FetchError("unexpected /users response", "data") from None


def fetch_repos(login, token=None):
    """All public repos owned by the user (forks included, so the count can be cross-checked)."""
    return paginate(f"/users/{login}/repos?type=owner&sort=full_name", token)


def stars_and_languages(login, repos, token=None):
    own = [r for r in repos if not r.get("fork")]
    stars = sum(int(r.get("stargazers_count", 0)) for r in own)
    langs = {}
    for r in own:
        langs[r["name"]] = get_json(f"/repos/{login}/{r['name']}/languages", token)
    return stars, langs


# ---------------------------------------------------------------------------- contributions
def parse_graphql_calendar(payload):
    """Parse a GraphQL response -> (days, total_from_github)."""
    if payload.get("errors"):
        msgs = "; ".join(str(e.get("message", e))[:120] for e in payload["errors"][:3])
        kind = "auth" if re.search(r"(?i)forbidden|permission|scope|resource not accessible|bad credentials", msgs) else "http"
        raise FetchError(f"GraphQL errors: {msgs}", kind)
    try:
        cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        days = [{"date": d["date"], "level": LEVELS[d["contributionLevel"]], "count": int(d["contributionCount"])}
                for w in cal["weeks"] for d in w["contributionDays"]]
        return days, int(cal["totalContributions"])
    except (KeyError, TypeError, ValueError):
        raise FetchError("unexpected GraphQL calendar shape", "data") from None


GQL = ("query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to)"
       "{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}")


def graphql_calendar(login, year, token):
    if not token:
        raise FetchError("no token for GraphQL", "auth")
    raw, _ = _request(API + "/graphql", token, body={"query": GQL, "variables": {"login": login, "from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"}})
    try:
        payload = json.loads(raw)
    except ValueError:
        raise FetchError("invalid GraphQL JSON", "data") from None
    days, total = parse_graphql_calendar(payload)
    return [d for d in days if d["date"].startswith(str(year))], total


def parse_html_calendar(html):
    """Parse the public contribution page -> (days, total_or_None). Day cells are <td data-date data-level id>,
    counts live in <tool-tip for=id> text ('No contributions on ...' / 'N contribution(s) on ...')."""
    tips = {m.group(1): m.group(2) for m in re.finditer(r'<tool-tip\b[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html)}
    days = []
    for m in re.finditer(r"<td\b([^>]*)>", html):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        if "data-date" not in a:
            continue
        tip = tips.get(a.get("id", ""), "")
        mm = re.match(r"(\d+) contribution", tip)
        if mm:
            count = int(mm.group(1))
        elif tip.startswith("No contributions"):
            count = 0
        else:
            raise FetchError(f"no tooltip for {a['data-date']}", "data")
        days.append({"date": a["data-date"], "level": int(a.get("data-level", 0)), "count": count})
    t = re.search(r"([\d,]+)\s+contributions?\s+in\s+(?:the\s+last\s+year|\d{4})", html)
    return days, (int(t.group(1).replace(",", "")) if t else None)


def html_calendar(login, year):
    raw, _ = _request(f"{WEB}/users/{login}/contributions?from={year}-01-01&to={year}-12-31", None, accept="text/html")
    days, total = parse_html_calendar(raw.decode("utf-8", "replace"))
    return [d for d in days if d["date"].startswith(str(year))], total


def fetch_calendar(login, years, token=None, log=print):
    """Per year: GraphQL if a token exists, otherwise (or on auth/permission failure) the public page."""
    days, sources = [], set()
    for y in years:
        got = None
        if token:
            try:
                got = graphql_calendar(login, y, token); sources.add("graphql")
            except FetchError as e:
                if e.kind in ("network", "rate_limit"):
                    raise
                log(f"::warning::GraphQL calendar for {y} unavailable ({e.kind}); falling back to the public calendar page")
        if got is None:
            got = html_calendar(login, y); sources.add("html")
        days.extend(got[0])
        yield_total = got[1]
        if yield_total is not None and yield_total != sum(d["count"] for d in got[0]):
            raise FetchError(f"calendar {y}: GitHub total {yield_total} != sum of days {sum(d['count'] for d in got[0])}", "data")
    days.sort(key=lambda d: d["date"])
    return days, ("graphql" if sources == {"graphql"} else "html" if sources == {"html"} else "mixed")


# ---------------------------------------------------------------------------- orchestration
def collect(login, today, token=None, log=print):
    """Fetch everything and return the stats data dict (schema: see render.py)."""
    prof = fetch_profile(login, token)
    repos = fetch_repos(login, token)
    stars, langs = stars_and_languages(login, repos, token)
    first_year = int(prof["created_at"][:4])
    years = list(range(first_year, today.year + 1))
    days, source = fetch_calendar(login, years, token, log)
    return {"mode": "live", "snapshot_date": today.isoformat(), "source": source, "repo_count_listed": len(repos),
            "user": prof, "stars": stars, "languages": langs, "calendar": days}
