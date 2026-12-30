"""LinkedIn source for find_jobs.py. OFF unless search.json has "sources": {"linkedin": true}.

It reads LinkedIn's public, signed-out job search and job pages, slowly: one search at a time, a few seconds
between requests, and it stops for the run when LinkedIn starts rate-limiting. It never signs in and never
uses anyone's LinkedIn account. LinkedIn's User Agreement doesn't allow automated access to its site, so
this is opt-in and at the user's own risk.
"""
import datetime as dt
import html
import random
import re
import shutil
import subprocess
import time
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (compatible; job-search-skills-kit/0.1; personal job search)"  # says what it is; no browser disguise
DEFAULTS = {
    "radius_miles": 50, "max_pages_per_search": 4, "max_detail_fetches": 40, "seconds_between_requests": 5,
    "max_consecutive_429": 5, "max_total_429": 20, "max_search_minutes": 30, "repost_gap_days": 7,
    "ids_per_day": 450000,
}


class Unavailable(Exception):
    """LinkedIn didn't answer (rate limit or network), which is not the same as the job being closed."""


class Session:
    def __init__(self, cfg):
        self.cfg = cfg
        self.n429 = 0
        self.consec = 0
        self.stopped = ""
        self.deadline = time.time() + 60 * cfg["max_search_minutes"]

    def get(self, url):
        for attempt in range(3):
            if self.stopped:
                return ""
            if time.time() > self.deadline:
                self.stopped = "time limit (%d min)" % self.cfg["max_search_minutes"]
                return ""
            time.sleep(self.cfg["seconds_between_requests"] + random.random() * 3)
            code, body = fetch(url)
            if code == 200:
                self.consec = 0
                return body
            if code in (400, 404, 410):
                return ""
            if code == 429:
                self.n429 += 1
                self.consec += 1
                if self.consec >= self.cfg["max_consecutive_429"] or self.n429 >= self.cfg["max_total_429"]:
                    self.stopped = "LinkedIn rate limit (%d HTTP 429 replies, %d in a row)" % (self.n429, self.consec)
                    return ""
            time.sleep(30 * (attempt + 1))
        return ""


def fetch(url):
    """(status, text). Uses curl when available (what this was tested with), else urllib."""
    if shutil.which("curl"):
        cmd = ["curl", "-s", "-L", "--max-time", "30", "-A", UA, "-H", "Accept-Language: en-US,en;q=0.9",
               "-H", "Accept: text/html", "-w", "\n__HTTP__%{http_code}", url]
        try:
            out = subprocess.run(cmd, capture_output=True, timeout=45).stdout.decode("utf-8", "replace")
        except Exception:
            return 0, ""
        m = re.search(r"\n__HTTP__(\d+)$", out)
        return (int(m.group(1)) if m else 0), re.sub(r"\n__HTTP__\d+$", "", out)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def parse_cards(page):
    out = []
    for ch in re.split(r'(?=<(?:div|a)[^>]*data-entity-urn="urn:li:jobPosting:)', page or ""):
        m = re.search(r"urn:li:jobPosting:(\d+)", ch)
        if not m:
            continue
        def grab(rx):
            g = re.search(rx, ch, re.S)
            return clean(g.group(1)) if g else ""
        c = {"li_id": m.group(1), "title": grab(r"base-search-card__title[^>]*>\s*(.*?)\s*<"),
             "company": grab(r"base-search-card__subtitle[^>]*>\s*(?:<a[^>]*>)?\s*(.*?)\s*<"),
             "location": grab(r"job-search-card__location[^>]*>\s*(.*?)\s*<")}
        t = re.search(r'<time[^>]*datetime="([^"]+)"[^>]*>\s*(.*?)\s*</time>', ch, re.S)
        c["posted"], c["ago"] = (t.group(1), clean(t.group(2))) if t else ("", "")
        if c["title"]:
            out.append(c)
    return out


def age_days(ago, date):
    m = re.search(r"(\d+)\s+(minute|hour|day|week|month)", ago or "")
    if m:
        return int(m.group(1)) * {"minute": 1 / 1440, "hour": 1 / 24, "day": 1, "week": 7, "month": 30}[m.group(2)]
    try:
        return (dt.date.today() - dt.date.fromisoformat(date)).days
    except (ValueError, TypeError):
        return None


def keywords_from(cfg):
    li = cfg.get("linkedin") or {}
    if li.get("keywords"):
        return li["keywords"]
    titles = cfg.get("titles") or []
    return [" OR ".join('"%s"' % t for t in titles)] if titles else []


def scan(ws, flt, show_all, role_key):
    cfg = dict(DEFAULTS)
    cfg.update({k: v for k, v in (ws.cfg.get("linkedin") or {}).items() if k in DEFAULTS})
    days = flt.days
    sess = Session(cfg)
    found, order = {}, []
    stats = {"scanned": 0, "filtered_title": 0, "already_seen": 0, "reposts": 0, "relists": 0, "same_role": 0,
             "multi_city": 0, "closed": 0, "kept": 0}
    for kw in keywords_from(ws.cfg):
        for loc in ws.cfg.get("locations", []):
            query = loc.get("linkedin_query")
            if not query or sess.stopped:
                continue
            q = {"keywords": kw, "location": query, "f_TPR": "r%d" % (days * 86400)}
            if loc.get("remote"):
                q["f_WT"] = "2"
            else:
                q["distance"] = str(loc.get("radius_miles") or cfg["radius_miles"])
            start = 0
            for page in range(cfg["max_pages_per_search"]):
                if sess.stopped:
                    break
                qs = urllib.parse.urlencode(sorted(q.items()))
                url = ("https://www.linkedin.com/jobs/search?" + qs if page == 0 else
                       "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?%s&start=%d" % (qs, start))
                cards = parse_cards(sess.get(url))
                if not cards:
                    break
                start += len(cards)
                new = 0
                for c in cards:
                    c["matched_location"] = loc.get("label", query)
                    if loc.get("remote"):
                        c["workplace"] = "remote"
                    if c["li_id"] not in found:
                        found[c["li_id"]] = c
                        order.append(c["li_id"])
                        new += 1
                if new == 0 or len(cards) < 10:
                    break
    stats["scanned"] = len(order)
    # A repost keeps its old job ID but gets a fresh date. IDs rise ~ids_per_day, so a big gap means a repost.
    ref = max((int(i) for i in order), default=0)
    seen_ids, seen_roles = ws.seen()
    relist = [s.lower() for s in (ws.cfg.get("skip_companies") or [])]
    kept, by_role = [], {}
    for i in order:
        c = found[i]
        if not flt.title_ok(c["title"]):
            stats["filtered_title"] += 1
            continue
        jid = "li-" + i
        if not show_all and jid in seen_ids:
            stats["already_seen"] += 1
            continue
        posted_days = age_days(c.get("ago"), c.get("posted"))
        gap = (ref - int(i)) / cfg["ids_per_day"] - (posted_days or 0)
        if posted_days is not None and gap > cfg["repost_gap_days"]:
            stats["reposts"] += 1
            continue
        if any((c.get("company") or "").lower().startswith(s) for s in relist):
            stats["relists"] += 1
            continue
        rk = role_key(c["title"], c["company"])
        first = seen_roles.get(rk)
        if not show_all and first and age_days("", first) is not None and age_days("", first) <= flt.repost_window:
            stats["same_role"] += 1
            continue
        if rk in by_role:
            by_role[rk]["location"] += " / " + c.get("location", "")
            stats["multi_city"] += 1
            continue
        by_role[rk] = c
        kept.append(c)
    out = []
    for c in kept[: cfg["max_detail_fetches"]]:
        try:
            p = fetch_posting(c["li_id"], sess)
        except Unavailable:
            break
        if not p:
            stats["closed"] += 1
            continue
        p["matched_location"] = c["matched_location"]
        if c.get("workplace") and not p.get("workplace"):
            p["workplace"] = c["workplace"]
        p["posted"] = p.get("posted") or c.get("posted", "")
        out.append(p)
    stats["kept"] = len(out)
    stats["summary"] = "scanned %d, kept %d (%d other titles, %d already seen, %d reposts, %d relists, %d same role seen before, %d multi-city)%s" % (
        stats["scanned"], stats["kept"], stats["filtered_title"], stats["already_seen"], stats["reposts"], stats["relists"],
        stats["same_role"], stats["multi_city"], (". PARTIAL: stopped early: %s; the next scan covers the rest" % sess.stopped) if sess.stopped else "")
    return out, stats


def fetch_posting(job_id, sess=None):
    """One public job page -> posting dict (with applicants), or None when it's gone."""
    url = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/%s" % job_id
    if sess:
        page = sess.get(url)
        if not page and sess.stopped:
            raise Unavailable(sess.stopped)
    else:
        page = ""
        for attempt in range(3):
            time.sleep(1 + 10 * attempt)
            code, page = fetch(url)
            if code == 200:
                break
            if code in (404, 410):
                return None
            page = ""
        if not page:
            raise Unavailable("LinkedIn didn't answer (HTTP %s)" % code)
    if not page:
        return None
    def grab(rx):
        g = re.search(rx, page, re.S)
        return clean(g.group(1)) if g else ""
    title = grab(r"top-card-layout__title[^>]*>\s*(.*?)\s*<")
    if not title:
        return None
    crit = ["%s: %s" % (clean(a), clean(b)) for a, b in re.findall(
        r"description__job-criteria-subheader[^>]*>\s*(.*?)\s*<.*?description__job-criteria-text[^>]*>\s*(.*?)\s*<", page, re.S)]
    d = re.search(r"show-more-less-html__markup[^>]*>(.*?)</div>", page, re.S)
    desc = d.group(1) if d else ""
    desc = re.sub(r"<br\s*/?>", "\n", desc)
    desc = re.sub(r"<li[^>]*>", "\n- ", desc)
    desc = re.sub(r"</(p|ul|ol|h\d)>", "\n\n", desc)
    desc = html.unescape(re.sub(r"<[^>]+>", "", desc))
    desc = re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]+", " ", desc)).strip()
    applicants = grab(r"num-applicants__caption[^>]*>\s*(.*?)\s*<")
    m1, m2, m3 = re.search(r"first (\d+)", applicants, re.I), re.search(r"over (\d+)", applicants, re.I), re.search(r"(\d+)", applicants)
    count = "<%s" % m1.group(1) if m1 else "%s+" % m2.group(1) if m2 else m3.group(1) if m3 else ""
    ago = grab(r"posted-time-ago__text[^>]*>\s*(.*?)\s*<")
    days = age_days(ago, "")
    workplace = ""
    if re.search(r"\bremote\b", (grab(r"topcard__flavor topcard__flavor--bullet[^>]*>\s*(.*?)\s*<") + " " + " ".join(crit)).lower()):
        workplace = "remote"
    return {
        "id": "li-%s" % job_id, "source": "linkedin", "native_id": str(job_id), "linkedin_id": str(job_id),
        "company": grab(r"topcard__org-name-link[^>]*>\s*(.*?)\s*<"), "title": title,
        "location": grab(r"topcard__flavor topcard__flavor--bullet[^>]*>\s*(.*?)\s*<"), "workplace": workplace,
        "posted": (dt.date.today() - dt.timedelta(days=int(days))).isoformat() if days is not None else "",
        "posted_note": ago, "applicants": count, "applicants_text": applicants,
        "url": "https://www.linkedin.com/jobs/view/%s" % job_id, "found_via": "LinkedIn",
        "description": ("\n".join("- " + x for x in crit) + "\n\n" if crit else "") + desc,
    }
