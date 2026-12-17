"""Pre-post check for one tailored resume. Run it before a pick goes to the tracker, and again before shipping.

Usage: python3 -I scripts/check_resume.py <job folder>
Prints FAIL / WARN lines, then RESULT=PASS or RESULT=FAIL. Never post a resume that fails.

Checks (FAIL unless noted):
  - every number in the resume appears in profile/experience_bank.md (truth)
  - company, title, dates and location of each job match profile/base_resume.json
  - at most 4 bullets per job; one red note per line, each starting with a grade S/A/B/C/D
  - the page count of the last export (.check.pdf or the final PDF) is 1
  - tracker_meta.json has a job summary and a screen table (jd_brief.summary, jd_brief.screen)
  - phrases banned in profile/resume_rules.md: any rule line written as  Never use "phrase"  is checked here
  - WARN: a line over ~200 characters (may wrap to 3 lines), a Skills item containing a comma
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
problems = []


def fail(msg):
    problems.append(("FAIL", msg))


def warn(msg):
    problems.append(("WARN", msg))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def numbers_in(text):
    # 18%, 1,200, 40+, 3, 2022 ... -> normalized digit strings
    out = []
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", text):
        out.append(m.group(0).replace(",", ""))
    return out


def pdf_pages(path):
    js = ("ObjC.import('PDFKit'); var d = $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath('%s'));"
          " d.isNil() ? -1 : d.pageCount" % path.replace("'", "\\'"))
    try:
        return int(subprocess.run(["osascript", "-l", "JavaScript", "-e", js], capture_output=True, text=True,
                                  timeout=30).stdout.strip())
    except Exception:
        return -1


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    folder = os.path.abspath(sys.argv[1])
    resume = json.loads(read(os.path.join(folder, "resume.json")))
    base = json.loads(read(os.path.join(ROOT, "profile", "base_resume.json")))
    bank = read(os.path.join(ROOT, "profile", "experience_bank.md"))
    bank_numbers = set(numbers_in(bank)) | set(numbers_in(json.dumps(base)))

    lines = []  # (where, text, note)
    for i, s in enumerate(resume.get("summary", [])):
        lines.append(("Summary %d" % (i + 1), s, (resume.get("summary_notes") or [None] * 99)[i] if i < len(resume.get("summary_notes") or []) else None))
    base_jobs = {(j.get("company"), j.get("title")): j for j in base.get("experience", [])}
    for j in resume.get("experience", []):
        key = (j.get("company"), j.get("title"))
        if key not in base_jobs:
            fail("Job %s / %s isn't in base_resume.json (company and title must not change)" % key)
        else:
            b = base_jobs[key]
            for field in ("dates", "location"):
                if (j.get(field) or "") != (b.get(field) or ""):
                    fail("%s: %s changed from %r to %r" % (j.get("company"), field, b.get(field), j.get(field)))
        bullets, notes = j.get("bullets") or [], j.get("notes") or []
        if len(bullets) > 4:
            fail("%s has %d bullets (4 at most)" % (j.get("company"), len(bullets)))
        for k, t in enumerate(bullets):
            lines.append(("%s bullet %d" % (j.get("company"), k + 1), t, notes[k] if k < len(notes) else None))
    for i, s in enumerate(resume.get("skills", [])):
        text = "%s: %s" % (s.get("label"), " · ".join(s.get("items") or []))
        notes = resume.get("skills_notes") or []
        lines.append(("Skills %d" % (i + 1), text, notes[i] if i < len(notes) else None))
        if any("," in it and not re.search(r"\(.*,.*\)", it) for it in s.get("items") or []):
            warn("Skills %d: an item contains a comma; separate items with ' · '" % (i + 1))

    banned = re.findall(r'[Nn]ever use\s+"([^"]+)"', read(os.path.join(ROOT, "profile", "resume_rules.md"))) \
        if os.path.exists(os.path.join(ROOT, "profile", "resume_rules.md")) else []

    for where, text, note in lines:
        for n in numbers_in(text):
            if n not in bank_numbers:
                fail("%s: the number %s isn't in the experience bank: %s" % (where, n, text[:90]))
        if not note:
            fail("%s: no red note (every line needs a grade and why)" % where)
        elif not re.match(r"^[SABCD]\b", note.strip()):
            fail("%s: the red note doesn't start with a grade S/A/B/C/D: %s" % (where, note[:60]))
        if not where.startswith("Skills") and len(text) > 200:
            warn("%s: %d characters, may wrap to 3 lines; check the preview" % (where, len(text)))
        for phrase in banned:
            if phrase.lower() in text.lower():
                fail('%s: uses "%s" (banned in resume_rules.md)' % (where, phrase))

    pdfs = [p for p in (".check.pdf", "check.pdf") if os.path.exists(os.path.join(folder, p))]
    finals = [f for f in os.listdir(folder) if f.endswith(".pdf") and "ANNOTATED" not in f and "check" not in f]
    target = os.path.join(folder, pdfs[0]) if pdfs else (os.path.join(folder, finals[0]) if finals else None)
    if not target:
        fail("No exported PDF to check the page count (export the DRAFT to .check.pdf first)")
    else:
        n = pdf_pages(target)
        if n != 1:
            fail("%s has %s pages (must be 1)" % (os.path.basename(target), n))

    meta_path = os.path.join(folder, "tracker_meta.json")
    if os.path.exists(meta_path):
        brief = (json.loads(read(meta_path)).get("jd_brief") or {})
        if not (brief.get("summary") or "").strip():
            fail("tracker_meta.json: no jd_brief.summary (the short job summary the tracker shows)")
        if not brief.get("screen"):
            fail("tracker_meta.json: no jd_brief.screen (what they screen on, your evidence, match)")
    else:
        warn("No tracker_meta.json yet (write it before posting to the tracker)")

    for kind, msg in problems:
        print("%s: %s" % (kind, msg))
    print("RESULT=%s" % ("FAIL" if any(k == "FAIL" for k, _ in problems) else "PASS"))


if __name__ == "__main__":
    main()
