#!/usr/bin/env python3
"""Find new job postings on company career pages (and on LinkedIn, if the user turned it on).

Run from the job-search folder (or pass --workspace). Python 3.9+, standard library only.

  scan                 Check every company on the watchlist (and LinkedIn if on) for new matching postings.
  verify URL ...       Check job links, e.g. from a web search: still open? posted when? Keeps the matches.
  detect NAME|URL ...  Find which careers system a company uses; --add puts it on the watchlist.
  post URL             Save one job post (a careers-site or LinkedIn job link) as Markdown.
  record RUN           After grading, mark a run's postings as seen so they never come back.

Company feeds are the public job-board APIs that careers sites are built on (Greenhouse, Lever, Ashby,
Workable, SmartRecruiters) plus Workday career sites. They need no key and no sign-in.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (compatible; job-search-skills-kit/0.1; personal job search)"
TODAY = dt.date.today()
_last_request = [0.0]
_pause = [1.0]
_busy_hosts = set()   # sites that asked us to slow down (HTTP 429) this run: leave them alone until the next run


class Unavailable(Exception):
    """The site didn't answer usefully (busy, blocked, down). Not the same as a closed job: try again later."""

# ----------------------------------------------------------------------------- helpers

def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def http(url, body=None, tries=3, timeout=25, accept="application/json", headers=None):
    """GET (or POST JSON when body is given). Returns (status, text). 404/410 come back as-is, no retry."""
    hdrs = {"User-Agent": UA, "Accept": accept, "Accept-Language": "en-US,en;q=0.9"}
    if headers:
        hdrs.update(headers)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    host = urllib.parse.urlparse(url).netloc.lower()
    if host in _busy_hosts:
        return 429, ""
    for attempt in range(tries):
        wait = _pause[0] - (time.time() - _last_request[0])
        if wait > 0:
            time.sleep(wait)
        _last_request[0] = time.time()
        try:
            req = urllib.request.Request(url, data=data, headers=hdrs, method="POST" if data else "GET")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404, 410):
                return e.code, e.read().decode("utf-8", "replace")
            if attempt < tries - 1:
                time.sleep(5 * (attempt + 1) * (3 if e.code == 429 else 1))
                continue
            if e.code == 429:
                _busy_hosts.add(host)
            return e.code, ""
        except urllib.error.URLError as e:
            if isinstance(getattr(e, "reason", None), ssl.SSLError) and shutil.which("curl"):
                return curl(url, body, timeout, accept, hdrs)
            if attempt < tries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            return 0, ""
        except (socket.timeout, ConnectionError, ssl.SSLError):
            if attempt < tries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            return 0, ""
    return 0, ""


def curl(url, body, timeout, accept, hdrs):
    """Fallback for Pythons without working SSL certificates: use the system curl."""
    cmd = ["curl", "-s", "-L", "--max-time", str(timeout), "-w", "\n__HTTP__%{http_code}"]
    for k, v in hdrs.items():
        if k.lower() == "user-agent":
            cmd += ["-A", v]
        else:
            cmd += ["-H", "%s: %s" % (k, v)]
    if body is not None:
        cmd += ["--data-binary", json.dumps(body)]
    cmd.append(url)
    try:
        out = subprocess.run(cmd, capture_output=True, timeout=timeout + 10).stdout.decode("utf-8", "replace")
    except Exception:
        return 0, ""
    m = re.search(r"\n__HTTP__(\d+)$", out)
    code = int(m.group(1)) if m else 0
    return code, re.sub(r"\n__HTTP__\d+$", "", out)


def get_json(url, body=None, **kw):
    code, text = http(url, body, **kw)
    if code != 200 or not text.strip():
        return code, None
    try:
        return code, json.loads(text)
    except ValueError:
        return code, None


def detail_json(url, body=None):
    """For checking one posting: None when it's gone (404/410); raises Unavailable when the site didn't answer."""
    code, text = http(url, body)
    if code in (404, 410):
        return None
    if code == 403 and '"S22"' in text:   # Workday's "permission denied", which it gives for jobs taken off the site
        raise Unavailable("probably closed, Workday no longer shows it")
    try:
        d = json.loads(text) if code == 200 else None
    except ValueError:
        d = None
    if d is None:
        raise Unavailable({0: "the site didn't answer", 429: "the site was busy"}.get(code, "the site answered HTTP %d" % code))
    return d


def html_to_text(s):
    if not s:
        return ""
    if "&lt;" in s and "<" not in s:
        s = html.unescape(s)  # Greenhouse sends escaped HTML
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", s)
    s = re.sub(r"(?i)<br\s*/?>", "\n", s)
    s = re.sub(r"(?i)<li[^>]*>", "\n- ", s)
    s = re.sub(r"(?i)<h[1-6][^>]*>", "\n\n", s)
    s = re.sub(r"(?i)</(p|div|ul|ol|h[1-6]|tr|table|section)>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def safe_id(*parts):
    s = "-".join(str(p) for p in parts if p)
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", s).strip("-")
    if len(s) > 120:
        s = s[:100] + "-" + hashlib.sha1(s.encode()).hexdigest()[:10]
    return s


def iso_date(v):
    """Many date shapes -> 'YYYY-MM-DD' (or '')."""
    if v in (None, ""):
        return ""
    if isinstance(v, (int, float)):  # epoch ms (Lever)
        return dt.datetime.fromtimestamp(v / 1000, dt.timezone.utc).date().isoformat()
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(v))
    return m.group(1) if m else ""


def workday_posted(text):
    """'Posted Today' / 'Posted Yesterday' / 'Posted 3 Days Ago' / 'Posted 30+ Days Ago' -> date."""
    t = (text or "").lower()
    if "today" in t:
        return TODAY.isoformat()
    if "yesterday" in t:
        return (TODAY - dt.timedelta(days=1)).isoformat()
    m = re.search(r"(\d+)\+?\s*day", t)
    return (TODAY - dt.timedelta(days=int(m.group(1)))).isoformat() if m else ""


def days_old(date):
    try:
        return (TODAY - dt.date.fromisoformat(date)).days
    except ValueError:
        return None


def display_name(slug):
    return " ".join(w.capitalize() for w in re.split(r"[-_]+", slug or "") if w)


def slug_words(name):
    base = re.sub(r"[^a-z0-9 ]+", "", (name or "").lower().replace("&", " and ")).split()
    if not base:
        return []
    out = ["".join(base), "-".join(base), base[0]]
    if base[-1] in ("inc", "llc", "co", "corp", "company", "labs", "technologies", "hq") and len(base) > 1:
        out.append("".join(base[:-1]))
    seen, res = set(), []
    for s in out:
        if s and s not in seen:
            seen.add(s)
            res.append(s)
    return res

# ----------------------------------------------------------------------------- workspace

class Workspace:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.search_dir = os.path.join(self.root, "search")
        if not os.path.isdir(self.search_dir):
            die("No search/ folder in %s. Run this from your job-search folder, or set up find-jobs first." % self.root)
        self.cfg = load_json(os.path.join(self.search_dir, "search.json"))
        if not self.cfg:
            die("Missing search/search.json. The find-jobs skill writes it from your profile.")
        self.watchlist_path = os.path.join(self.search_dir, "companies.json")
        self.seen_path = os.path.join(self.search_dir, "seen.tsv")

    def watchlist(self):
        return load_json(self.watchlist_path, []) or []

    def save_watchlist(self, items):
        save_json(self.watchlist_path, items)

    def seen(self):
        ids, roles = set(), {}
        try:
            with open(self.seen_path, encoding="utf-8") as f:
                for line in f:
                    c = line.rstrip("\n").split("\t")
                    if not c or c[0] == "id":
                        continue
                    ids.add(c[0])
                    if len(c) > 5:
                        roles.setdefault(role_key(c[5], c[4]), c[1])
        except FileNotFoundError:
            pass
        return ids, roles

    def new_run(self):
        stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
        d = os.path.join(self.search_dir, "runs", stamp)
        os.makedirs(os.path.join(d, "posts"), exist_ok=True)
        return stamp, d

    def run_dir(self, stamp):
        d = os.path.join(self.search_dir, "runs", stamp)
        if not os.path.isdir(d):
            die("No run %s in search/runs/." % stamp)
        return d


def role_key(title, company):
    t = re.sub(r"\s*[\[(][A-Z]{1,5}-?\d{3,}[\])]", "", title or "")
    return (re.sub(r"\s+", " ", t).strip() + "|" + (company or "").strip()).lower()

# ----------------------------------------------------------------------------- filters

class Filters:
    def __init__(self, cfg, days):
        self.include = [s.lower() for s in cfg.get("title_include", [])]
        self.exclude = [s.lower() for s in cfg.get("title_exclude", [])]
        self.unless = {k.lower(): [w.lower() for w in v] for k, v in (cfg.get("title_exclude_unless") or {}).items()}
        self.locations = cfg.get("locations", [])
        self.skip = [s.lower() for s in cfg.get("skip_companies", [])]
        self.days = days
        self.repost_window = int(cfg.get("repost_window_days", 60))

    def title_ok(self, title):
        t = (title or "").lower()
        if self.include and not any(w in t for w in self.include):
            return False
        if any(re.search(r"\b%s\b" % re.escape(w), t) for w in self.exclude):
            return False
        for k, words in self.unless.items():
            if re.search(r"\b%s\b" % re.escape(k), t) and not any(re.search(r"\b%s" % re.escape(w), t) for w in words):
                return False
        return True

    def location_ok(self, p):
        """Returns the matching location label, or ''."""
        if not self.locations:
            return "any"
        loc = (p.get("location") or "").lower().strip()
        remote = p.get("workplace") == "remote" or "remote" in loc
        if not loc and not remote:
            p["location_note"] = "location not listed, check the post"
            return "Not listed"
        for L in self.locations:
            if L.get("remote"):
                if not remote:
                    continue
                countries = [c.lower() for c in L.get("countries", [])]
                if not countries:
                    return L.get("label", "Remote")
                text = loc + " " + (p.get("country") or "").lower()
                if any(re.search(r"(^|[^a-z])%s([^a-z]|$)" % re.escape(c), text) for c in countries):
                    return L.get("label", "Remote")
                if not re.search(r"[a-z]{3,}", re.sub(r"remote|anywhere|worldwide|global", "", loc)):
                    p["location_note"] = "remote, country not stated"
                    return L.get("label", "Remote")
            else:
                if any(m.lower() in loc for m in L.get("match", [])):
                    return L.get("label", "")
        return ""

    def skip_company(self, company):
        c = (company or "").lower()
        return any(c.startswith(s) for s in self.skip)

    def fresh(self, p):
        if not p.get("posted"):
            p["posted_note"] = p.get("posted_note") or "posted date not shown"
            return True
        age = days_old(p["posted"])
        return age is None or age <= self.days

# ----------------------------------------------------------------------------- careers systems

def gh_api(c):
    return "https://boards-api%s.greenhouse.io/v1/boards/%s" % (".eu" if c.get("region") == "eu" else "", c["slug"])


def lever_api(c):
    return "https://api%s.lever.co/v0/postings/%s" % (".eu" if c.get("region") == "eu" else "", c["slug"])


def greenhouse_list(c, titles):
    code, d = get_json(gh_api(c) + "/jobs")
    if not d:
        return code, []
    out = []
    for j in d.get("jobs", []):
        out.append({
            "id": safe_id("gh", c["slug"], j.get("id")), "source": "greenhouse", "native_id": str(j.get("id")),
            "company": c.get("company") or j.get("company_name") or c["slug"], "title": j.get("title", ""),
            "location": (j.get("location") or {}).get("name", ""),
            "posted": iso_date(j.get("first_published") or j.get("updated_at")),
            "url": j.get("absolute_url", ""), "needs_detail": True,
        })
    return code, out


def greenhouse_detail(c, p):
    d = detail_json("%s/jobs/%s" % (gh_api(c), p["native_id"]))
    if not d or d.get("status") == 404:
        return False
    p["description"] = html_to_text(d.get("content", ""))
    p["title"] = d.get("title") or p.get("title", "")
    p["location"] = (d.get("location") or {}).get("name", p.get("location", ""))
    p["posted"] = iso_date(d.get("first_published") or d.get("updated_at")) or p.get("posted", "")
    p["url"] = d.get("absolute_url") or p.get("url", "")
    if not c.get("company") and d.get("company_name"):
        p["company"] = d["company_name"]
    return True


def lever_item(c, j):
    cat = j.get("categories") or {}
    locs = cat.get("allLocations") or ([cat.get("location")] if cat.get("location") else [])
    parts = [j.get("descriptionPlain") or html_to_text(j.get("description", ""))]
    for L in j.get("lists") or []:
        parts.append("%s\n%s" % (L.get("text", ""), html_to_text(L.get("content", ""))))
    parts.append(j.get("additionalPlain") or html_to_text(j.get("additional", "")))
    pay = ""
    sr = j.get("salaryRange") or {}
    if sr.get("min") and sr.get("max"):
        pay = "%s %s–%s %s" % (sr.get("currency", ""), format(sr["min"], ","), format(sr["max"], ","), (sr.get("interval") or "").replace("-", " "))
    wt = (j.get("workplaceType") or "").lower()
    return {
        "id": safe_id("lever", c["slug"], j.get("id")), "source": "lever", "native_id": j.get("id"),
        "company": c.get("company") or display_name(c["slug"]), "title": j.get("text", ""), "location": " / ".join(l for l in locs if l),
        "workplace": {"remote": "remote", "hybrid": "hybrid", "onsite": "onsite", "on-site": "onsite"}.get(wt, ""),
        "country": j.get("country", ""), "posted": iso_date(j.get("createdAt")), "url": j.get("hostedUrl", ""),
        "apply_url": j.get("applyUrl", ""), "pay": pay.strip(), "description": "\n\n".join(x for x in parts if x).strip(),
    }


def lever_list(c, titles):
    code, d = get_json(lever_api(c) + "?mode=json")
    if not isinstance(d, list):
        return code, []
    return code, [lever_item(c, j) for j in d]


def ashby_item(c, j):
    locs = [j.get("location") or ""] + [(x or {}).get("location", "") for x in j.get("secondaryLocations") or []]
    comp = j.get("compensation") or {}
    wt = (j.get("workplaceType") or "").lower()
    return {
        "id": safe_id("ashby", c["slug"], j.get("id")), "source": "ashby", "native_id": j.get("id"),
        "company": c.get("company") or display_name(c["slug"]), "title": j.get("title", ""), "location": " / ".join(l for l in locs if l),
        "workplace": "remote" if j.get("isRemote") or wt == "remote" else {"hybrid": "hybrid", "onsite": "onsite"}.get(wt, ""),
        "country": (((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry") or ""),
        "posted": iso_date(j.get("publishedAt")), "url": j.get("jobUrl", ""), "apply_url": j.get("applyUrl", ""),
        "pay": comp.get("scrapeableCompensationSalarySummary") or comp.get("compensationTierSummary") or "",
        "description": j.get("descriptionPlain") or html_to_text(j.get("descriptionHtml", "")),
        "listed": j.get("isListed", True),
    }


def ashby_list(c, titles):
    code, d = get_json("https://api.ashbyhq.com/posting-api/job-board/%s?includeCompensation=true" % urllib.parse.quote(c["slug"]))
    if not d:
        return code, []
    return code, [ashby_item(c, j) for j in d.get("jobs", []) if j.get("isListed", True)]


def workable_list(c, titles):
    code, d = get_json("https://apply.workable.com/api/v1/widget/accounts/%s?details=true" % urllib.parse.quote(c["slug"]))
    if not d:
        return code, []
    out = []
    for j in d.get("jobs", []):
        loc = ", ".join(x for x in [j.get("city"), j.get("state"), j.get("country")] if x)
        out.append({
            "id": safe_id("workable", c["slug"], j.get("shortcode")), "source": "workable", "native_id": j.get("shortcode"),
            "company": c.get("company") or d.get("name") or c["slug"], "title": j.get("title", ""), "location": loc,
            "workplace": "remote" if j.get("telecommuting") else "", "country": j.get("country", ""),
            "posted": iso_date(j.get("published_on") or j.get("created_at")), "url": j.get("url") or j.get("shortlink", ""),
            "apply_url": j.get("application_url", ""), "description": html_to_text(j.get("description", "")),
        })
    return code, out


def sr_location(loc):
    loc = loc or {}
    return loc.get("fullLocation") or ", ".join(x for x in [loc.get("city"), loc.get("region"), loc.get("country")] if x)


def smartrecruiters_list(c, titles):
    seen, out, code = set(), [], 0
    for q in titles or [""]:
        url = "https://api.smartrecruiters.com/v1/companies/%s/postings?limit=100&q=%s" % (urllib.parse.quote(c["slug"]), urllib.parse.quote(q))
        code, d = get_json(url)
        if not d:
            continue
        for j in d.get("content", []):
            if j.get("id") in seen:
                continue
            seen.add(j.get("id"))
            loc = j.get("location") or {}
            out.append({
                "id": safe_id("sr", c["slug"], j.get("id")), "source": "smartrecruiters", "native_id": j.get("id"),
                "company": c.get("company") or (j.get("company") or {}).get("name") or c["slug"], "title": j.get("name", ""),
                "location": sr_location(loc), "workplace": "remote" if loc.get("remote") else "", "country": loc.get("country", ""),
                "posted": iso_date(j.get("releasedDate")), "url": "https://jobs.smartrecruiters.com/%s/%s" % (c["slug"], j.get("id")),
                "needs_detail": True,
            })
    return (200 if out else code), out


def smartrecruiters_detail(c, p):
    d = detail_json("https://api.smartrecruiters.com/v1/companies/%s/postings/%s" % (urllib.parse.quote(c["slug"]), p["native_id"]))
    if not d or d.get("active") is False:
        return False
    secs = ((d.get("jobAd") or {}).get("sections") or {})
    parts = []
    for k in ("companyDescription", "jobDescription", "qualifications", "additionalInformation"):
        s = secs.get(k) or {}
        if s.get("text"):
            parts.append("%s\n%s" % (s.get("title", ""), html_to_text(s["text"])))
    p["description"] = "\n\n".join(parts)
    p["posted"] = iso_date(d.get("releasedDate")) or p.get("posted", "")
    p["apply_url"] = d.get("applyUrl", "")
    p["url"] = d.get("postingUrl") or p.get("url", "")
    return True


def workday_base(c):
    return "https://%s/wday/cxs/%s/%s" % (c["host"], c["tenant"], c["site"])


def workday_list(c, titles):
    seen, out, code = set(), [], 0
    for q in titles or [""]:
        for offset in (0, 20, 40):
            code, d = get_json(workday_base(c) + "/jobs", body={"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": q})
            if not d:
                break
            posts = d.get("jobPostings") or []
            for j in posts:
                path = j.get("externalPath", "")
                if not path or path in seen:
                    continue
                seen.add(path)
                req = (j.get("bulletFields") or [""])[0] or path.rsplit("_", 1)[-1]
                out.append({
                    "id": safe_id("workday", c["tenant"], req), "source": "workday", "native_id": path,
                    "company": c.get("company") or c["tenant"], "title": j.get("title", ""), "location": j.get("locationsText", ""),
                    "posted": workday_posted(j.get("postedOn")), "posted_note": j.get("postedOn", ""),
                    "url": "https://%s/%s%s" % (c["host"], c["site"], path), "needs_detail": True,
                })
            if len(posts) < 20 or offset + 20 >= (d.get("total") or 0):
                break
    return (200 if out else code), out


def workday_detail(c, p):
    d = detail_json(workday_base(c) + p["native_id"])
    info = (d or {}).get("jobPostingInfo")
    if not info:
        return False
    locs = [info.get("location", "")] + list(info.get("additionalLocations") or [])
    p["location"] = " / ".join(l for l in locs if l) or p.get("location", "")
    p["posted"] = iso_date(info.get("startDate")) or workday_posted(info.get("postedOn")) or p.get("posted", "")
    p["posted_note"] = info.get("postedOn", "")
    p["description"] = html_to_text(info.get("jobDescription", ""))
    p["url"] = info.get("externalUrl") or p.get("url", "")
    if "remote" in (info.get("remoteType") or "").lower():
        p["workplace"] = "remote"
    return info.get("canApply", True) is not False


def workday_from_address(c, native_id, note):
    """A posting Workday wouldn't show us: what its address says, so the person can judge it."""
    parts = [urllib.parse.unquote(x) for x in native_id.split("/")[2:]]
    words = [re.sub(r"[\s-]+", " ", x).strip() for x in (parts[-1].split("_")[0], parts[0] if len(parts) == 2 else "")]
    return {
        "id": safe_id("workday", c["tenant"], native_id.rsplit("_", 1)[-1]), "source": "workday",
        "company": c.get("company") or display_name(c["tenant"]), "title": words[0], "location": words[1],
        "workplace": "remote" if re.search(r"\bremote\b", " ".join(words).lower()) else "",
        "url": "https://%s/%s%s" % (c["host"], c["site"], native_id), "note": note,
    }


SYSTEMS = {
    "greenhouse": (greenhouse_list, greenhouse_detail),
    "lever": (lever_list, None),
    "ashby": (ashby_list, None),
    "workable": (workable_list, None),
    "smartrecruiters": (smartrecruiters_list, smartrecruiters_detail),
    "workday": (workday_list, workday_detail),
}

# ----------------------------------------------------------------------------- links

LINK_PATTERNS = [
    ("greenhouse", re.compile(r"(?:job-)?boards(\.eu)?\.greenhouse\.io/(?:embed/job_app\?for=)?([A-Za-z0-9_-]+)(?:/jobs/|&token=)(\d+)")),
    ("lever", re.compile(r"jobs(\.eu)?\.lever\.co/([A-Za-z0-9_.-]+)/([0-9a-f-]{36})")),
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([^/?#\s]+)/([0-9a-f-]{36})")),
    ("workable", re.compile(r"apply\.workable\.com/([A-Za-z0-9_-]+)/j/([A-Z0-9]+)")),
    ("smartrecruiters", re.compile(r"(?:jobs|careers)\.smartrecruiters\.com/([A-Za-z0-9_-]+)/(\d+)")),
    ("workday", re.compile(r"([a-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([A-Za-z0-9_-]+)/(?:job|details)((?:/(?!apply(?:[/?#\s]|$))[^/?#\s]+){1,2})")),   # the place in the address is optional
    ("linkedin", re.compile(r"linkedin\.com/jobs/view/(?:[^/?#\s]*?-)?(\d{6,})|linkedin\.com/jobs/.*[?&]currentJobId=(\d{6,})")),
]


def parse_link(url):
    """Job link -> (system, company dict, native id) or None."""
    for system, rx in LINK_PATTERNS:
        m = rx.search(url)
        if not m:
            continue
        g = m.groups()
        if system == "greenhouse":
            return system, {"ats": system, "slug": g[1], "region": "eu" if g[0] else ""}, g[2]
        if system == "lever":
            return system, {"ats": system, "slug": g[1], "region": "eu" if g[0] else ""}, g[2]
        if system in ("ashby", "workable", "smartrecruiters"):
            return system, {"ats": system, "slug": urllib.parse.unquote(g[0])}, g[1]
        if system == "workday":
            host = "%s.%s.myworkdayjobs.com" % (g[0], g[1])
            return system, {"ats": system, "host": host, "tenant": g[0], "site": g[2]}, "/job" + g[3]
        if system == "linkedin":
            return system, {"ats": "linkedin"}, g[0] or g[1]
    return None


def fetch_one(system, c, native_id):
    """Fetch one posting by id. Returns the posting dict, or None when it's closed or gone."""
    if system == "greenhouse":
        p = {"id": safe_id("gh", c["slug"], native_id), "source": system, "native_id": native_id, "company": c.get("company") or c["slug"]}
        return p if greenhouse_detail(c, p) else None
    if system == "lever":
        j = detail_json("%s/%s" % (lever_api(c), native_id))
        return lever_item(c, j) if isinstance(j, dict) and j.get("id") else None
    if system == "ashby":
        d = detail_json("https://api.ashbyhq.com/posting-api/job-board/%s?includeCompensation=true" % urllib.parse.quote(c["slug"]))
        for j in (d or {}).get("jobs", []):
            if j.get("id") == native_id and j.get("isListed", True):
                return ashby_item(c, j)
        return None
    if system == "workable":
        d = detail_json("https://apply.workable.com/api/v2/accounts/%s/jobs/%s" % (urllib.parse.quote(c["slug"]), native_id))
        if not d or d.get("state") not in (None, "published"):
            return None
        loc = d.get("location") or {}
        return {
            "id": safe_id("workable", c["slug"], native_id), "source": system, "native_id": native_id,
            "company": c.get("company") or c["slug"], "title": d.get("title", ""),
            "location": ", ".join(x for x in [loc.get("city"), loc.get("region"), loc.get("country")] if x),
            "workplace": "remote" if d.get("remote") else (d.get("workplace") or "").replace("on_site", "onsite"),
            "country": loc.get("country", ""), "posted": iso_date(d.get("published")),
            "url": "https://apply.workable.com/%s/j/%s/" % (c["slug"], native_id),
            "description": "\n\n".join(html_to_text(d.get(k, "")) for k in ("description", "requirements", "benefits") if d.get(k)),
        }
    if system == "smartrecruiters":
        p = {"id": safe_id("sr", c["slug"], native_id), "source": system, "native_id": native_id, "company": c.get("company") or c["slug"],
             "url": "https://jobs.smartrecruiters.com/%s/%s" % (c["slug"], native_id)}
        d = detail_json("https://api.smartrecruiters.com/v1/companies/%s/postings/%s" % (urllib.parse.quote(c["slug"]), native_id))
        if not d or d.get("active") is False:
            return None
        loc = d.get("location") or {}
        p.update({"title": d.get("name", ""), "location": sr_location(loc), "workplace": "remote" if loc.get("remote") else "",
                  "country": loc.get("country", ""), "company": c.get("company") or (d.get("company") or {}).get("name") or c["slug"]})
        smartrecruiters_detail(c, p)
        return p
    if system == "workday":
        p = {"id": safe_id("workday", c["tenant"], native_id.rsplit("_", 1)[-1]), "source": system, "native_id": native_id,
             "company": c.get("company") or c["tenant"], "title": "", "url": "https://%s/%s%s" % (c["host"], c["site"], native_id)}
        d = detail_json(workday_base(c) + native_id)
        info = (d or {}).get("jobPostingInfo")
        if not info:
            return None
        p["title"] = info.get("title", "")
        if not c.get("company") and (d.get("hiringOrganization") or {}).get("name"):
            p["company"] = re.sub(r"^[A-Z]{2,6}-", "", d["hiringOrganization"]["name"])
        return p if workday_detail(c, p) else None
    if system == "linkedin":
        sys.path.insert(0, HERE)
        import linkedin  # noqa: E402  (only loaded when a LinkedIn link is given)
        return linkedin.fetch_posting(native_id)
    return None

# ----------------------------------------------------------------------------- output

def post_markdown(p):
    p["title"] = (p.get("title") or "").strip()
    lines = ["# %s — %s" % (p.get("title", ""), p.get("company", "")), ""]
    def add(label, key):
        if p.get(key):
            lines.append("- %s: %s" % (label, p[key]))
    add("Job ID", "id")
    add("URL", "url")
    add("Apply", "apply_url")
    add("Location", "location")
    add("Location note", "location_note")
    add("Workplace", "workplace")
    if p.get("posted"):
        age = days_old(p["posted"])
        lines.append("- Posted: %s%s" % (p["posted"], " (%d days ago)" % age if age is not None else ""))
    elif p.get("posted_note"):
        lines.append("- Posted: %s" % p["posted_note"])
    add("Pay", "pay")
    add("Applicants", "applicants")
    add("Found via", "found_via")
    desc = p.get("description") or "(No description in the feed; open the URL to read it.)"
    desc = re.sub(r"(?m)^([-•*])[ \t]*\n+(?=\S)", r"\1 ", desc)   # a bullet marker alone on its line joins its text
    lines += ["", "## Description", "", desc, ""]
    return "\n".join(lines)


def write_run(run_dir, stamp, kept, stats, append=False, unchecked=()):
    path = os.path.join(run_dir, "candidates.json")
    existing = load_json(path, {}) if append else {}
    by_id = {c["id"]: c for c in existing.get("candidates", [])}
    for p in kept:
        with open(os.path.join(run_dir, "posts", p["id"] + ".md"), "w", encoding="utf-8") as f:
            f.write(post_markdown(p))
        row = {k: v for k, v in p.items() if k not in ("description", "needs_detail", "native_id")}
        row["post_file"] = os.path.join("search", "runs", stamp, "posts", p["id"] + ".md")
        by_id[p["id"]] = row
    rows = sorted(by_id.values(), key=lambda r: r.get("posted") or "0000", reverse=True)
    st = existing.get("stats", {}) if append else {}
    for k, v in stats.items():
        st[k] = st.get(k, 0) + v if isinstance(v, int) and not isinstance(v, bool) else v
    left = {u["id"]: u for u in list(existing.get("unchecked", [])) + list(unchecked) if u["id"] not in by_id}
    out = {"run": stamp, "stats": st, "candidates": rows}
    if left:
        out["unchecked"] = list(left.values())   # Workday links the site wouldn't show us: for the person to judge
    save_json(path, out)
    return path


def pid_alive(pid):
    """Is this process still running? (Never signals it: on Windows os.kill would end it.)"""
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


class Lock:
    def __init__(self, ws):
        self.path = os.path.join(ws.search_dir, ".scan.lock")

    def __enter__(self):
        try:
            with open(self.path) as f:
                pid = int(f.read().strip() or 0)
            if pid and pid != os.getpid() and pid_alive(pid):
                die("Another scan is already running (pid %d). Not starting a second one." % pid, 3)
        except (FileNotFoundError, ValueError):
            pass
        with open(self.path, "w") as f:
            f.write(str(os.getpid()))
        return self

    def __exit__(self, *a):
        try:
            os.remove(self.path)
        except OSError:
            pass

# ----------------------------------------------------------------------------- commands

def filter_postings(ws, postings, flt, show_all, stats, found_via):
    seen_ids, seen_roles = ws.seen()
    by_role, kept = {}, []
    for p in postings:
        p.setdefault("found_via", found_via)
        if flt.skip_company(p.get("company")):
            stats["skipped_company"] += 1
            continue
        if not flt.title_ok(p.get("title")):
            stats["filtered_title"] += 1
            continue
        loc = (p.get("location") or "").strip()
        if not (p.get("needs_detail") and (not loc or re.match(r"^\d+ locations?$", loc, re.I))):
            label = flt.location_ok(p)
            if not label:
                stats["filtered_location"] += 1
                continue
            p["matched_location"] = label
        if not flt.fresh(p):
            stats["too_old"] += 1
            continue
        if not show_all and p["id"] in seen_ids:
            stats["already_seen"] += 1
            continue
        rk = role_key(p.get("title"), p.get("company"))
        first = seen_roles.get(rk)
        if not show_all and first and (days_old(first) or 0) <= flt.repost_window:
            stats["same_role_seen_before"] += 1
            continue
        if rk in by_role:  # same role in several cities: one row, all locations
            first = by_role[rk]
            if p.get("location") and p["location"] not in first.get("location", ""):
                first["location"] = (first.get("location", "") + " / " + p["location"]).strip(" /")
            stats["multi_city_duplicates"] += 1
            continue
        by_role[rk] = p
        kept.append(p)
    return kept


def complete_details(kept, flt, stats, cap):
    """Fetch full posts where the list had none (newest first, up to the run cap), then re-check locations."""
    out = []
    for p in sorted(kept, key=lambda x: x.get("posted") or "0000", reverse=True):
        c = p.pop("_company", None)
        if len(out) >= cap:
            stats["over_run_limit"] += 1
            continue
        if p.pop("needs_detail", False):
            try:
                ok = SYSTEMS[c["ats"]][1](c, p)
            except Unavailable:
                stats["couldnt_check"] = stats.get("couldnt_check", 0) + 1   # not recorded, so it comes back next run
                continue
            if not ok:
                stats["closed_when_checked"] += 1
                continue
            if not flt.fresh(p):
                stats["too_old"] += 1
                continue
        if not p.get("matched_location"):
            label = flt.location_ok(p)
            if not label:
                stats["filtered_location"] += 1
                continue
            p["matched_location"] = label
        out.append(p)
    return out


def cmd_scan(args):
    ws = Workspace(args.workspace)
    cfg = ws.cfg
    _pause[0] = float((cfg.get("limits") or {}).get("seconds_between_requests", 1))
    days = args.days or int(cfg.get("posted_within_days", 3))
    flt = Filters(cfg, days)
    sources = cfg.get("sources") or {"company_feeds": True}
    titles = cfg.get("titles", [])
    cap = int((cfg.get("limits") or {}).get("max_new_per_run", 40))
    stats = {k: 0 for k in ("companies_checked", "companies_failed", "postings_seen", "skipped_company", "filtered_title",
                            "filtered_location", "too_old", "already_seen", "same_role_seen_before", "multi_city_duplicates",
                            "closed_when_checked", "couldnt_check", "over_run_limit", "kept")}
    failed = []
    with Lock(ws):
        stamp, run_dir = ws.new_run()
        kept = []
        if sources.get("company_feeds", True):
            postings = []
            for c in ws.watchlist():
                if c.get("paused"):
                    continue
                fn = SYSTEMS.get(c.get("ats"), (None, None))[0]
                if not fn:
                    continue
                code, items = fn(c, titles)
                stats["companies_checked"] += 1
                if code != 200 and not items:
                    stats["companies_failed"] += 1
                    failed.append("%s (%s)" % (c.get("company") or c.get("slug"), code or "no answer"))
                    continue
                for p in items:
                    p["_company"] = c
                postings += items
            stats["postings_seen"] += len(postings)
            kept = filter_postings(ws, postings, flt, args.all, stats, "company careers page")
            kept = complete_details(kept, flt, stats, cap)
        if sources.get("linkedin"):
            sys.path.insert(0, HERE)
            import linkedin
            li_kept, li_stats = linkedin.scan(ws, flt, args.all, role_key)
            for k, v in li_stats.items():
                stats["linkedin_" + k] = v
            have = {role_key(p.get("title"), p.get("company")) for p in kept}
            kept += [p for p in li_kept if role_key(p.get("title"), p.get("company")) not in have]
        stats["kept"] = len(kept)
        path = write_run(run_dir, stamp, kept, stats)
    print("Checked %d companies%s. Saw %d open postings; kept %d new ones posted in the last %d days." % (
        stats["companies_checked"], (" (%d didn't answer: %s)" % (len(failed), ", ".join(failed[:8]))) if failed else "",
        stats["postings_seen"], len(kept), days))
    print("Dropped: %d other titles, %d other locations, %d older, %d already seen, %d same role seen before, "
          "%d multi-city duplicates, %d closed, %d skipped companies, %d over the run limit." % (
              stats["filtered_title"], stats["filtered_location"], stats["too_old"], stats["already_seen"],
              stats["same_role_seen_before"], stats["multi_city_duplicates"], stats["closed_when_checked"],
              stats["skipped_company"], stats["over_run_limit"]))
    if stats["couldnt_check"]:
        print("Couldn't check %d postings (the site was busy); they'll come back in the next run." % stats["couldnt_check"])
    if sources.get("linkedin"):
        print("LinkedIn: %s" % stats.get("linkedin_summary", "no summary"))
    print("RUN=%s" % stamp)
    print(path)


def cmd_verify(args):
    ws = Workspace(args.workspace)
    cfg = ws.cfg
    _pause[0] = float((cfg.get("limits") or {}).get("seconds_between_requests", 1))
    days = args.days or int(cfg.get("posted_within_days", 3))
    flt = Filters(cfg, days)
    urls = list(args.urls)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            urls += [u.strip() for u in f if u.strip() and not u.startswith("#")]
    watch = ws.watchlist()
    known = {(c.get("ats"), (c.get("slug") or c.get("tenant") or "").lower()) for c in watch}
    stats = {k: 0 for k in ("links", "not_a_job_link", "linkedin_off", "closed", "couldnt_check", "filtered_title", "filtered_location", "too_old", "already_seen",
                            "same_role_seen_before", "multi_city_duplicates", "skipped_company", "kept", "kept_unchecked")}
    postings, new_companies, done, unchecked = [], [], set(), []
    seen_ids, _ = ws.seen()
    for u in urls:
        stats["links"] += 1
        parsed = parse_link(u)
        if not parsed:
            stats["not_a_job_link"] += 1
            continue
        if parsed[0] == "linkedin" and not (cfg.get("sources") or {}).get("linkedin"):
            stats["linkedin_off"] += 1
            continue
        system, c, nid = parsed
        if (system, nid) in done:
            continue
        done.add((system, nid))
        try:
            p = fetch_one(system, c, nid)
        except Exception as e:  # Unavailable (busy or blocked), or LinkedIn's
            if system == "workday":   # keep it if its address fits the search; the person decides
                p = workday_from_address(c, nid, str(e))
                if not flt.title_ok(p["title"]):
                    stats["filtered_title"] += 1
                elif not flt.location_ok(p):
                    stats["filtered_location"] += 1
                elif flt.skip_company(p["company"]):
                    stats["skipped_company"] += 1
                elif p["id"] in seen_ids and not args.all:
                    stats["already_seen"] += 1
                else:
                    stats["kept_unchecked"] += 1
                    unchecked.append(p)
                continue
            stats["couldnt_check"] += 1
            print("couldn't check (%s): %s" % (e, u))
            continue
        if not p:
            stats["closed"] += 1
            print("closed or gone: %s" % u)
            continue
        p["found_via"] = "web search"
        postings.append(p)
        key = (system, (c.get("slug") or c.get("tenant") or "").lower())
        if system != "linkedin" and key not in known and flt.title_ok(p.get("title")):
            known.add(key)
            c["company"] = p.get("company", "")
            new_companies.append(c)
    kept = filter_postings(ws, postings, flt, args.all, stats, "web search")
    stats["kept"] = len(kept)
    if args.run:
        run_dir = ws.run_dir(args.run)
        stamp = args.run
    else:
        stamp, run_dir = ws.new_run()
    path = write_run(run_dir, stamp, kept, {"web_" + k: v for k, v in stats.items()}, append=bool(args.run), unchecked=unchecked)
    if args.add_companies and new_companies:
        for c in new_companies:
            c["added"] = TODAY.isoformat()
            c["via"] = "web search"
        ws.save_watchlist(watch + new_companies)
    print("Checked %d links: %d closed or gone, %d not job links%s%s; kept %d (dropped %d other titles, %d other locations, "
          "%d older than %d days, %d already seen)." % (stats["links"], stats["closed"], stats["not_a_job_link"],
                                                        ", %d LinkedIn links skipped (LinkedIn is off)" % stats["linkedin_off"] if stats["linkedin_off"] else "",
                                                        ", %d couldn't be checked (the site was busy; try them again later)" % stats["couldnt_check"] if stats["couldnt_check"] else "", len(kept),
                                                        stats["filtered_title"], stats["filtered_location"], stats["too_old"], days, stats["already_seen"]))
    if unchecked:
        print("Kept %d Workday links the site wouldn't let us check. Open them and judge for yourself:" % len(unchecked))
        for p in unchecked:
            print("  %s · %s · %s  (%s)\n    %s" % (p["title"], p["company"], p["location"] or "location not listed", p["note"], p["url"]))
    if new_companies:
        print("%s %d new companies to the watchlist: %s" % ("Added" if args.add_companies else "Found", len(new_companies),
                                                        ", ".join(c.get("company") or c.get("slug") or c.get("tenant") for c in new_companies)))
    print("RUN=%s" % stamp)
    print(path)


CAREERS_PAGES = [
    ("greenhouse", re.compile(r"(?:job-)?boards(?:-api)?(\.eu)?\.greenhouse\.io/(?:v1/boards/|embed/job_board(?:/js)?\?for=)?([A-Za-z0-9_-]+)")),
    ("lever", re.compile(r"jobs(\.eu)?\.lever\.co/([A-Za-z0-9_.-]+)")),
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([^/?#\"'\s]+)")),
    ("workable", re.compile(r"apply\.workable\.com/([A-Za-z0-9_-]+)")),
    ("smartrecruiters", re.compile(r"(?:jobs|careers)\.smartrecruiters\.com/([A-Za-z0-9_-]+)")),
    ("workday", re.compile(r"([a-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([A-Za-z0-9_-]+)")),
]


def careers_match(text):
    for system, rx in CAREERS_PAGES:
        m = rx.search(text or "")
        if m and not (system == "greenhouse" and m.group(2) in ("embed", "v1")):
            return system, m.groups()
    return None, None


def detect_one(name_or_url):
    """Company name or careers URL -> (watchlist entry, open job count, sample titles), or (None, 0, [])."""
    s = name_or_url.strip()
    tries = []
    if re.match(r"https?://", s):
        parsed = parse_link(s)
        if parsed and parsed[0] != "linkedin":
            tries.append(parsed[1])
        else:
            system, g = careers_match(s)
            if not system:
                code, page = http(s, accept="text/html")
                system, g = careers_match(page)
            if system in ("greenhouse", "lever"):
                tries.append({"ats": system, "slug": g[1], "region": "eu" if g[0] else ""})
            elif system == "workday":
                tries.append({"ats": system, "host": "%s.%s.myworkdayjobs.com" % (g[0], g[1]), "tenant": g[0], "site": g[2]})
            elif system:
                tries.append({"ats": system, "slug": urllib.parse.unquote(g[0])})
    else:
        # A company can have an old, nearly empty board on one system and its real one on another:
        # check every system for each spelling and keep the board with the most open jobs.
        for slug in slug_words(s):
            best = None
            for system in ("greenhouse", "ashby", "lever", "workable", "smartrecruiters"):
                c = {"ats": system, "slug": slug, "company": s}
                code, items = SYSTEMS[system][0](c, [""])
                if code == 200 and items and (best is None or len(items) > best[1]):
                    best = (c, len(items), [p.get("title", "") for p in items[:3]])
            if best:
                return best
        return None, 0, []
    for c in tries:
        code, items = SYSTEMS[c["ats"]][0](c, [""])
        if code == 200 and items:
            return c, len(items), [p.get("title", "") for p in items[:3]]
    return None, 0, []


def cmd_detect(args):
    ws = Workspace(args.workspace) if args.add else None
    _pause[0] = 0.5
    watch = ws.watchlist() if ws else []
    have = {(c.get("ats"), (c.get("slug") or c.get("tenant") or "").lower()) for c in watch}
    added = []
    for item in args.names:
        name, _, url = item.partition("=") if not re.match(r"https?://", item) else ("", "", item)
        c, n, sample = detect_one(url or name)
        if not c:
            print("NOT FOUND\t%s\t(give its careers page URL instead: \"%s=https://...\")" % (item, name or "Company"))
            continue
        c["company"] = name or c.get("company") or c.get("slug") or c.get("tenant")
        c = {k: v for k, v in c.items() if v}
        print("FOUND\t%s\t%s\t%s\t%d open jobs, e.g. %s" % (c["company"], c["ats"], c.get("slug") or "%s/%s" % (c.get("host"), c.get("site")),
                                                         n, "; ".join(sample)))
        key = (c["ats"], (c.get("slug") or c.get("tenant") or "").lower())
        if ws and key not in have:
            have.add(key)
            c["added"] = TODAY.isoformat()
            c["via"] = args.via
            added.append(c)
    if ws and added:
        ws.save_watchlist(watch + added)
        print("Added %d to search/companies.json" % len(added))


def cmd_post(args):
    _pause[0] = 0.5
    parsed = parse_link(args.url)
    if not parsed:
        die("Not a supported job link. Paste the post's text instead, or use your agent's web fetch.", 4)
    system, c, nid = parsed
    if system == "linkedin" and not (Workspace(args.workspace).cfg.get("sources") or {}).get("linkedin"):
        die("LinkedIn is off in search/search.json (see the find-jobs skill's sources.md before turning it on). "
            "Paste the post's text instead.", 4)
    try:
        p = fetch_one(system, c, nid)
    except Exception as e:  # Unavailable (busy or blocked), or LinkedIn's
        die("UNAVAILABLE: couldn't check it now (%s). Try again later, or paste the post's text." % e, 6)
    if not p:
        die("CLOSED: that posting is closed or no longer listed.", 5)
    p["found_via"] = p.get("found_via") or ("LinkedIn" if system == "linkedin" else "company careers page")
    md = post_markdown(p)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(md)
        print("OK\t%s\t%s\t%s" % (p["id"], p.get("title"), p.get("company")))
        print(args.out)
    else:
        print(md)


def cmd_record(args):
    ws = Workspace(args.workspace)
    run_dir = ws.run_dir(args.run)
    dec = load_json(os.path.join(run_dir, "decisions.json"))
    if dec is None:
        die("No decisions.json in that run. Write one decision per posting first (see the find-jobs skill).")
    seen_ids, _ = ws.seen()
    run = load_json(os.path.join(run_dir, "candidates.json"), {}) or {}
    cands = {c["id"]: c for c in run.get("unchecked", []) + run.get("candidates", [])}
    new = not os.path.exists(ws.seen_path)
    n = 0
    with open(ws.seen_path, "a", encoding="utf-8") as f:
        if new:
            f.write("id\tfirst_seen\tdecision\tgrade\tcompany\ttitle\turl\n")
        for d in dec:
            jid = d.get("id")
            if not jid or jid in seen_ids:
                continue
            c = cands.get(jid, {})
            row = [jid, TODAY.isoformat(), d.get("decision", ""), str(d.get("grade", "")), d.get("company") or c.get("company", ""),
                   d.get("title") or c.get("title", ""), d.get("url") or c.get("url", "")]
            f.write("\t".join(re.sub(r"[\t\n]+", " ", str(x)) for x in row) + "\n")
            seen_ids.add(jid)
            n += 1
    print("Recorded %d postings in search/seen.tsv" % n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workspace", default=".", help="your job-search folder (default: current folder)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="check the watchlist (and LinkedIn if on)")
    s.add_argument("--days", type=int, help="posted within this many days (default from search.json)")
    s.add_argument("--all", action="store_true", help="include postings already seen")
    s.set_defaults(fn=cmd_scan)
    v = sub.add_parser("verify", help="check job links, e.g. from a web search")
    v.add_argument("urls", nargs="*")
    v.add_argument("--file", help="a text file with one link per line")
    v.add_argument("--run", help="add the matches to this run (default: a new run)")
    v.add_argument("--days", type=int)
    v.add_argument("--all", action="store_true")
    v.add_argument("--add-companies", action="store_true", help="add companies found this way to the watchlist")
    v.set_defaults(fn=cmd_verify)
    d = sub.add_parser("detect", help="find a company's careers system")
    d.add_argument("names", nargs="+", help='company names, careers URLs, or "Name=URL"')
    d.add_argument("--add", action="store_true", help="add what's found to search/companies.json")
    d.add_argument("--via", default="you listed it")
    d.set_defaults(fn=cmd_detect)
    p = sub.add_parser("post", help="save one job post as Markdown")
    p.add_argument("url")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_post)
    r = sub.add_parser("record", help="mark a graded run's postings as seen")
    r.add_argument("run")
    r.set_defaults(fn=cmd_record)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
