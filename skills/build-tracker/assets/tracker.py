#!/usr/bin/env python3
"""Your job tracker, run on your own computer. Python 3.9+, standard library only.

Lives in <your job-search folder>/tracker/ next to index.html. Data is plain JSON files in tracker/data/.

  python3 tracker/tracker.py serve [--port 8765] [--open]   run the tracker page at http://127.0.0.1:8765
  python3 tracker/tracker.py list suggestions [--where status=approved]
  python3 tracker/tracker.py get applications/<id>
  python3 tracker/tracker.py set applications/<id> <file.json | ->     replace a whole entry
  python3 tracker/tracker.py merge applications/<id> '<json>'         change only the fields given
  python3 tracker/tracker.py delete applications/<id>
  python3 tracker/tracker.py card <job folder> [--rank N] [--print]   build a pick from a graded job folder
  python3 tracker/tracker.py ship <id> --pdf <file.pdf>               the final PDF is built: mark the job submitted
  python3 tracker/tracker.py inbox [--clear] [--wait SECONDS]        what the page asked your agent to do

Collections: suggestions (picks with a tailored resume), applications, scans, meta.
The server only listens on this computer (127.0.0.1) and refuses requests from other websites.
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
COLLECTIONS = ("suggestions", "applications", "scans", "meta")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
LOCK = threading.Lock()
MAX_BODY = 5 * 1024 * 1024


def now():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def doc_file(path):
    parts = (path or "").strip("/").split("/")
    if len(parts) != 2 or parts[0] not in COLLECTIONS or not ID_RE.match(parts[1]):
        raise ValueError("bad path %r: use <collection>/<id>, collection one of %s" % (path, ", ".join(COLLECTIONS)))
    return os.path.join(DATA, parts[0], parts[1] + ".json")


def read_doc(path):
    try:
        with open(doc_file(path), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def write_doc(path, data):
    fp = doc_file(path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + ".%d.tmp" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, fp)


def merge_doc(path, fields, create=True):
    """Change only the given top-level fields. A field set to {"__delete__": true} is removed."""
    with LOCK:
        cur = read_doc(path)
        if cur is None:
            if not create:
                raise KeyError("no such entry: %s" % path)
            cur = {}
        for k, v in fields.items():
            if isinstance(v, dict) and v.get("__delete__") is True:
                cur.pop(k, None)
            else:
                cur[k] = v
        write_doc(path, cur)
        return cur


def list_docs(collection):
    if collection not in COLLECTIONS:
        raise ValueError("unknown collection %r" % collection)
    d = os.path.join(DATA, collection)
    out, sig = [], hashlib.sha1()
    for fp in sorted(glob.glob(os.path.join(d, "*.json"))):
        doc_id = os.path.basename(fp)[:-5]
        try:
            st = os.stat(fp)
            with open(fp, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        sig.update(("%s:%d:%d;" % (doc_id, st.st_mtime_ns, st.st_size)).encode())
        out.append({"id": doc_id, "data": data})
    return out, sig.hexdigest()


def reveal(path):
    """Open the folder holding a file, but only inside this job-search folder."""
    full = os.path.realpath(os.path.join(WORKSPACE, path) if not os.path.isabs(path) else path)
    root = os.path.realpath(WORKSPACE)
    if not (full == root or full.startswith(root + os.sep)):
        raise ValueError("only files in your job-search folder")
    target = full if os.path.exists(full) else os.path.dirname(full)
    if not os.path.exists(target):
        raise FileNotFoundError(path)
    system = platform.system()
    if system == "Darwin":
        subprocess.Popen(["open", "-R", target] if os.path.isfile(target) else ["open", target])
    elif system == "Windows":
        subprocess.Popen(["explorer", "/select,", target] if os.path.isfile(target) else ["explorer", target])
    else:
        subprocess.Popen(["xdg-open", target if os.path.isdir(target) else os.path.dirname(target)])


# ------------------------------------------------------------------------------------------ server

class Handler(BaseHTTPRequestHandler):
    server_version = "JobTracker/1.0"

    def log_message(self, fmt, *args):
        if os.environ.get("TRACKER_LOG"):
            sys.stderr.write("%s\n" % (fmt % args))

    def allowed_host(self):
        port = self.server.server_address[1]
        return self.headers.get("Host", "") in ("127.0.0.1:%d" % port, "localhost:%d" % port, "[::1]:%d" % port)

    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith(("text/", "application/json")) else ""))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.allowed_host():
            return self.send(403, {"error": "forbidden host"})
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                with open(os.path.join(HERE, "index.html"), "rb") as f:
                    return self.send(200, f.read(), "text/html")
            if u.path == "/api/collection":
                docs, version = list_docs((q.get("name") or [""])[0])
                return self.send(200, {"docs": docs, "version": version})
            if u.path == "/api/doc":
                data = read_doc((q.get("path") or [""])[0])
                return self.send(200, {"exists": data is not None, "data": data})
            if u.path == "/api/ping":
                return self.send(200, {"ok": True})
        except ValueError as e:
            return self.send(400, {"error": str(e)})
        self.send(404, {"error": "not found"})

    def do_POST(self):
        # Only this page may write: same host, our own header (other sites can't send it without our OK), same origin.
        port = self.server.server_address[1]
        origin = self.headers.get("Origin")
        if not self.allowed_host() or self.headers.get("X-Tracker-Client") != "1" or (
                origin and origin not in ("http://127.0.0.1:%d" % port, "http://localhost:%d" % port, "http://[::1]:%d" % port)):
            return self.send(403, {"error": "forbidden"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > MAX_BODY:
                return self.send(413, {"error": "too large"})
            body = json.loads(self.rfile.read(n) or b"{}")
            u = urlparse(self.path)
            if u.path == "/api/doc":
                op, path, data = body.get("op"), body.get("path"), body.get("data") or {}
                if not isinstance(data, dict):
                    raise ValueError("data must be an object")
                if op == "set":
                    with LOCK:
                        write_doc(path, data)
                elif op in ("update", "merge"):
                    merge_doc(path, data, create=(op == "merge"))
                else:
                    raise ValueError("op must be set, update or merge")
                return self.send(200, {"ok": True})
            if u.path == "/api/notify":
                text = str(body.get("text") or "")[:2000]
                os.makedirs(DATA, exist_ok=True)
                with LOCK, open(os.path.join(DATA, "agent-inbox.jsonl"), "a", encoding="utf-8") as f:
                    f.write(json.dumps({"at": now(), "text": text}, ensure_ascii=False) + "\n")
                return self.send(200, {"ok": True})
            if u.path == "/api/reveal":
                reveal(str(body.get("path") or ""))
                return self.send(200, {"ok": True})
        except KeyError as e:
            return self.send(404, {"error": str(e)})
        except (ValueError, FileNotFoundError) as e:
            return self.send(400, {"error": str(e)})
        self.send(404, {"error": "not found"})


def cmd_serve(a):
    os.makedirs(DATA, exist_ok=True)
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    except OSError:
        print("Port %d is busy. Is the tracker already running? Open http://127.0.0.1:%d (or pick another port: --port 8766)"
              % (a.port, a.port))
        sys.exit(1)
    url = "http://127.0.0.1:%d" % a.port
    print("Your tracker: %s   (data: %s)   Stop with Ctrl+C." % (url, DATA))
    sys.stdout.flush()
    if a.open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


# ------------------------------------------------------------------------------------------ card

def find_profile(folder):
    d = folder
    for _ in range(6):
        p = os.path.join(d, "profile")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    return None


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60] or "job"


def with_base_notes(base, notes):
    """The base resume with grade-job's red notes for this job (brief.json "base_notes"), line for line."""
    r = json.loads(json.dumps(base))
    r["summary_notes"] = notes.get("summary_notes") or []
    r["skills_notes"] = notes.get("skills_notes") or []
    r["annotation_key"] = notes.get("annotation_key") or []
    for j, n in zip(r.get("experience") or [], notes.get("experience_notes") or []):
        j["notes"] = n or []
    return r


SCREEN_ROWS = 6   # the "what they screen on" table shows at most this many rows


def build_card(folder, rank=None):
    folder = os.path.abspath(folder)
    brief = load(os.path.join(folder, "brief.json"), {}) or {}
    resume = load(os.path.join(folder, "resume.json"))
    profile = find_profile(folder)
    base = {}
    if profile:
        base = load(os.path.join(profile, "base-resume.json")) or load(os.path.join(profile, "base_resume.json")) or {}
    doc_id = brief.get("job_id") or "%s-%s" % (slug(brief.get("company")), slug(brief.get("role")))
    doc_id = re.sub(r"[^A-Za-z0-9._-]+", "-", doc_id).strip("-")[:120]
    doc = {
        "company": brief.get("company", ""), "role": brief.get("role", ""), "level": brief.get("level", ""),
        "grade": brief.get("grade", ""), "score": brief.get("score"), "applicants": brief.get("applicants", ""),
        "location": brief.get("location", ""), "workplace": brief.get("workplace", ""), "posted": brief.get("posted", ""),
        "pay": brief.get("pay", ""), "job_url": brief.get("url", ""), "apply_url": brief.get("apply_url", ""),
        "why": brief.get("why", ""), "gaps": brief.get("gaps", ""), "source": brief.get("found_via", ""),
        "scan_date": dt.date.today().isoformat(), "rank": rank if rank is not None else brief.get("rank"),
        "jd_brief": {k: (brief.get(k)[:SCREEN_ROWS] if k == "screen" else brief.get(k))
                     for k in ("summary", "snapshot", "screen", "success", "methods", "nice", "watch") if brief.get(k)},
        "jd_parse": brief.get("parse") or {}, "status": "review", "job_folder": folder,
    }
    if doc_id.startswith("li-"):
        doc["linkedin_id"] = doc_id[3:]
    post = os.path.join(folder, "post.md")
    if os.path.exists(post):
        with open(post, encoding="utf-8") as f:
            text = f.read()
        m = re.search(r"## Description\s*\n(.*)", text, re.S)
        doc["jd_text"] = re.sub(r"\n{3,}", "\n\n", (m.group(1) if m else text)).strip()
    if not resume and base.get("experience"):
        # Not tailored yet: show the base resume so the person can start editing now. tailor-resume replaces it.
        resume, source = with_base_notes(base, brief.get("base_notes") or {}), "base"
    else:
        source = "tailored"
    if resume:
        doc["resume_source"] = source
        header = dict(base.get("header") or {})
        header.update(resume.get("header") or {})
        header["education"] = resume.get("education") or base.get("education")
        doc["header"] = header
        doc["resume"] = {
            "font": resume.get("font") or base.get("font", ""),
            "annotation_key": resume.get("annotation_key") or [], "summary": resume.get("summary") or [],
            "summary_notes": resume.get("summary_notes") or [],
            "experience": [dict({k: j.get(k) for k in ("company", "dates", "title", "location")},
                                bullets=j.get("bullets") or [], notes=j.get("notes") or []) for j in resume.get("experience") or []],
            "skills": resume.get("skills") or [], "skills_notes": resume.get("skills_notes") or [],
        }
        if resume.get("headline"):   # optional: no headline, no empty box on the page
            doc["resume"]["headline"] = resume["headline"]
        drafts = glob.glob(os.path.join(folder, "Resume_*_DRAFT.docx"))
        if drafts:
            doc["draft_docx_path"] = drafts[0]
    return doc_id, {k: v for k, v in doc.items() if v not in (None, "", [], {})}


# What the page writes; a new card never overwrites these on an entry that already exists.
USER_FIELDS = ("resume_edit", "line_comments", "general_comment", "edited_at", "decided_at", "applied_self", "notes")


def cmd_card(a):
    doc_id, doc = build_card(a.folder, a.rank)
    if a.print:
        print(json.dumps({"path": "suggestions/" + doc_id, "data": doc}, ensure_ascii=False, indent=2))
        return
    with LOCK:
        cur = read_doc("suggestions/" + doc_id) or {}
        keep = {k: cur[k] for k in USER_FIELDS if k in cur}
        if cur.get("resume_source") == "base" and doc.get("resume_source") == "tailored":
            # tailor-resume started from their edits and comments on the base resume, so the tailored copy replaces them
            for k in ("resume_edit", "line_comments", "general_comment"):
                keep.pop(k, None)
        if cur.get("status") in ("approved", "shipped", "passed"):
            keep["status"] = cur["status"]   # a decision the person made stays
        write_doc("suggestions/" + doc_id, {**doc, **keep})
    print("OK suggestions/%s  %s · %s · grade %s" % (doc_id, doc.get("company"), doc.get("role"), doc.get("grade", "?")))


# ------------------------------------------------------------------------------------------ ship

FOLLOW_UP_DAYS = 7
STAGES_BEFORE_SUBMITTED = (None, "", "ready")


def cmd_ship(a):
    """The final PDF is built: the pick is shipped and its application is marked submitted (stage "applied")."""
    pdf = os.path.abspath(a.pdf)
    if not os.path.isfile(pdf):
        raise ValueError("no such file: %s (build the final PDF first)" % a.pdf)
    doc_id = a.id.split("/", 1)[1] if a.id.startswith("suggestions/") else a.id
    today = dt.date.today()
    with LOCK:
        pick = read_doc("suggestions/" + doc_id)
        if pick is None:
            raise KeyError("no such pick: suggestions/%s" % doc_id)
        pick.update({"status": "shipped", "shipped_via": "agent", "shipped_at": now(), "final_pdf_path": pdf})
        app = read_doc("applications/" + doc_id) or {}
        for k in ("company", "role", "grade", "applicants", "job_url", "workplace", "source"):
            if pick.get(k) and not app.get(k):
                app[k] = pick[k]
        app.setdefault("origin", "agent")
        app["resume_file"] = pdf
        submitted = app.get("stage") in STAGES_BEFORE_SUBMITTED
        if submitted:
            app["stage"] = "applied"
            app["applied_on"] = today.isoformat()
            app["next_follow_up"] = (today + dt.timedelta(days=FOLLOW_UP_DAYS)).isoformat()
        entry = {"date": today.isoformat(), "source": "agent",
                 "text": "PDF exported, marked as submitted" if submitted else "New PDF exported"}
        app["updates"] = list(app.get("updates") or []) + [entry]
        app["last_update"] = entry
        write_doc("suggestions/" + doc_id, pick)
        write_doc("applications/" + doc_id, app)
    print("OK %s · %s  stage: %s  follow up: %s" % (app.get("company", "?"), app.get("role", "?"), app.get("stage"),
                                                  app.get("next_follow_up") or "none"))


# ------------------------------------------------------------------------------------------ CLI

def parse_where(items):
    conds = []
    for w in items or []:
        k, _, v = w.partition("=")
        conds.append((k, v))
    return conds


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=int(os.environ.get("TRACKER_PORT", 8765)))
    s.add_argument("--open", action="store_true", help="open the page in your browser")
    l = sub.add_parser("list")
    l.add_argument("collection")
    l.add_argument("--where", action="append", help="field=value (repeatable)")
    l.add_argument("--ids", action="store_true", help="only print ids")
    g = sub.add_parser("get")
    g.add_argument("path")
    st = sub.add_parser("set")
    st.add_argument("path")
    st.add_argument("file", help="a JSON file, or - for stdin")
    m = sub.add_parser("merge")
    m.add_argument("path")
    m.add_argument("json", nargs="?", help="the fields to change, as JSON")
    m.add_argument("--file")
    d = sub.add_parser("delete")
    d.add_argument("path")
    c = sub.add_parser("card")
    c.add_argument("folder")
    c.add_argument("--rank", type=int)
    c.add_argument("--print", action="store_true", help="print the entry instead of saving it (for a Claude page tracker)")
    sh = sub.add_parser("ship")
    sh.add_argument("id", help="the pick's id")
    sh.add_argument("--pdf", required=True, help="the final PDF")
    i = sub.add_parser("inbox")
    i.add_argument("--clear", action="store_true", help="empty it after printing")
    i.add_argument("--wait", type=int, default=0, help="wait up to this many seconds for something new")
    a = ap.parse_args()
    try:
        if a.cmd == "serve":
            return cmd_serve(a)
        if a.cmd == "list":
            docs, _ = list_docs(a.collection)
            conds = parse_where(a.where)
            docs = [d for d in docs if all(str(d["data"].get(k, "")) == v for k, v in conds)]
            if a.ids:
                print("\n".join(d["id"] for d in docs))
            else:
                print(json.dumps(docs, ensure_ascii=False, indent=2))
            return
        if a.cmd == "get":
            data = read_doc(a.path)
            if data is None:
                print("NOT FOUND %s" % a.path)
                sys.exit(1)
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return
        if a.cmd == "set":
            data = json.load(sys.stdin if a.file == "-" else open(a.file, encoding="utf-8"))
            with LOCK:
                write_doc(a.path, data)
            print("OK %s" % a.path)
            return
        if a.cmd == "merge":
            fields = json.load(open(a.file, encoding="utf-8")) if a.file else json.loads(a.json or "{}")
            merge_doc(a.path, fields)
            print("OK %s" % a.path)
            return
        if a.cmd == "delete":
            try:
                os.remove(doc_file(a.path))
            except FileNotFoundError:
                pass
            print("OK %s" % a.path)
            return
        if a.cmd == "card":
            return cmd_card(a)
        if a.cmd == "ship":
            return cmd_ship(a)
        if a.cmd == "inbox":
            fp = os.path.join(DATA, "agent-inbox.jsonl")
            deadline = time.time() + max(0, a.wait)
            while a.wait and not (os.path.exists(fp) and os.path.getsize(fp) > 0) and time.time() < deadline:
                time.sleep(2)
            try:
                with open(fp, encoding="utf-8") as f:
                    lines = [json.loads(x) for x in f if x.strip()]
            except FileNotFoundError:
                lines = []
            for x in lines:
                print("%s\t%s" % (x.get("at"), x.get("text")))
            if not lines:
                print("(nothing new)")
            if a.clear and lines:
                os.remove(fp)
            return
    except (ValueError, KeyError) as e:
        print("ERROR: %s" % e, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
