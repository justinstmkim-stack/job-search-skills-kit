#!/usr/bin/env python3
"""Check one tailored resume before it goes to the tracker, and again before it ships.

Usage: python3 check_resume.py <job folder> [--final] [--pdf <file.pdf>]
Prints FAIL / WARN lines, then RESULT=PASS or RESULT=FAIL. Never post or ship a resume that fails.

The job folder holds resume.json (and brief.json from grading). The profile is found in the folders above it
(profile/experience-bank.md, profile/base-resume.json, profile/resume-rules.md).

FAIL:
  - a number in the resume that isn't in the experience bank or base resume (truth)
  - a bullet whose note names a project, "(from: <project>)", that isn't in the bank or is under another job (truth)
  - a job whose company or title isn't in base-resume.json, or whose dates or location changed
  - more than 4 bullets for one job; a line without a red note; a note that doesn't start with a grade S/A/B/C/D
  - the page count of the PDF isn't 1 (--pdf, else .check.pdf, else the final PDF in the folder)
  - brief.json without a job summary or a "what they screen on" table
  - a phrase banned in resume-rules.md (any rule written as  Never use "phrase")
WARN: a line over ~200 characters (may wrap to 3 lines), a Skills item with a comma in it, no brief.json yet, bullets that
don't name their project, a bullet that opens like a duty ("Responsible for…"), and a job with measured results in the bank
and none in its bullets.

--final: the person approved this resume as it is (review-and-ship), so their wording wins. Only facts and the page
count can fail it; red notes, the number of bullets, banned phrases and brief.json are warnings.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_pdf import page_count  # noqa: E402

problems = []
final = False


def fail(msg):
    problems.append(("FAIL", msg))


def warn(msg):
    problems.append(("WARN", msg))


def style(msg):
    """A rule about how it's written: the person can overrule it by approving (--final)."""
    (warn if final else fail)(msg)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def find_profile(folder):
    d = folder
    for _ in range(6):
        if os.path.isdir(os.path.join(d, "profile")):
            return os.path.join(d, "profile")
        d = os.path.dirname(d)
    return None


def first(profile, *names):
    for n in names:
        p = os.path.join(profile, n)
        if os.path.exists(p):
            return p
    return None


def numbers_in(text):
    return [m.group(0).replace(",", "") for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", text)]


def plain(text):
    """Lowercase words only, so 'Payout survey (2024)' and 'payout survey 2024' are the same heading."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def same(a, b):
    a, b = plain(a), plain(b)
    return a == b or (min(len(a), len(b)) > 3 and (a in b or b in a))


def bank_sections(bank):
    """[(job heading, its text, [project headings under it])]: one per '## ' section of the experience bank."""
    out = []
    for part in re.split(r"(?m)^##[ \t]+", bank)[1:]:
        head, _, body = part.partition("\n")
        if not plain(head).startswith("don t claim"):
            out.append((head.strip(), body, re.findall(r"(?m)^#{3,4}[ \t]+(.+?)[ \t]*$", body)))
    return out


def projects_named(note):
    """The bank projects at the end of a red note: '… (from: Checkout redesign; Q3 survey)'."""
    i = note.lower().rfind("(from:")
    return [p.strip() for p in note[i + 6:].strip().rstrip(")").split(";") if p.strip()] if i >= 0 else []


def results_in(text):
    """Measured results in a bank section: every percentage, and the numbers on its Outcome lines (not years)."""
    found = set(re.findall(r"\d[\d,]*(?:\.\d+)?(?=\s*%)", text))
    for line in re.findall(r"(?im)^\s*[-*]\s+\**outcome\b.*$", text):
        found |= {n for n in numbers_in(line) if not re.fullmatch(r"(?:19|20)\d\d", n)}
    return {n.replace(",", "") for n in found}


DUTY = re.compile(r"(responsible for|in charge of|tasked with|duties included|helped|assisted|worked on|participated in|"
                  r"involved in)\b", re.I)


def check_impact_and_source(job, sections):
    """Every bullet names a bank project from its own job, and measured results in the bank get used."""
    company, bullets, notes = job.get("company") or "", job.get("bullets") or [], job.get("notes") or []
    mine = [x for x in sections if company and same(company, x[0])]
    unnamed = 0
    for k, text in enumerate(bullets):
        where = "%s bullet %d" % (company, k + 1)
        named = projects_named(notes[k]) if k < len(notes) and notes[k] else []
        unnamed += not named
        for name in named:
            homes = [head for head, _, projects in sections if same(name, head) or any(same(name, p) for p in projects)]
            if not homes:
                style('%s: "%s" isn\'t a project in the experience bank' % (where, name))
            elif mine and not any(head == x[0] for head in homes for x in mine):
                style('%s: "%s" is under %s in the experience bank, not this job' % (where, name, homes[0]))
        duty = DUTY.match(text.strip())
        if duty and not final:
            warn('%s: opens like a duty ("%s"); lead with what they drove or what changed' % (where, duty.group(0)))
    results = set().union(*[results_in(x[1]) for x in mine]) if mine else set()
    if results and bullets and not final and not any(n in results for t in bullets for n in numbers_in(t)):
        warn("%s: the bank has measured results (%s) and no bullet uses one" % (company, ", ".join(sorted(results)[:4])))
    return unnamed


def main():
    global final
    args = sys.argv[1:]
    if "--final" in args:
        final = True
        args.remove("--final")
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        sys.exit(0)
    pdf_arg = None
    if "--pdf" in args:
        i = args.index("--pdf")
        if i + 1 >= len(args):
            print(__doc__)
            sys.exit(2)
        pdf_arg = os.path.abspath(args[i + 1])
        del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    folder = os.path.abspath(args[0])
    if not os.path.isfile(os.path.join(folder, "resume.json")):
        print("No resume.json in %s. Give the job folder that holds resume.json." % folder)
        sys.exit(2)
    resume = json.loads(read(os.path.join(folder, "resume.json")))
    profile = find_profile(folder)
    if not profile:
        print("FAIL: no profile/ folder above %s (the experience bank is the only source of resume facts)" % folder)
        print("RESULT=FAIL")
        sys.exit(1)
    bank_path = first(profile, "experience-bank.md", "experience_bank.md")
    base_path = first(profile, "base-resume.json", "base_resume.json")
    rules_path = first(profile, "resume-rules.md", "resume_rules.md")
    bank = read(bank_path) if bank_path else ""
    base = json.loads(read(base_path)) if base_path else {}
    if not bank_path:
        fail("No profile/experience-bank.md: every number must trace to it")
    known_numbers = set(numbers_in(bank)) | set(numbers_in(json.dumps(base)))

    def nth(lst, i):
        return lst[i] if lst and i < len(lst) else None

    lines = []  # (where, text, note)
    sections, unnamed = bank_sections(bank), 0
    for i, s in enumerate(resume.get("summary") or []):
        lines.append(("Summary %d" % (i + 1), s, nth(resume.get("summary_notes"), i)))
    base_jobs = {(j.get("company"), j.get("title")): j for j in base.get("experience", [])}
    for j in resume.get("experience") or []:
        key = (j.get("company"), j.get("title"))
        if base_jobs and key not in base_jobs:
            fail("Job %s / %s isn't in base-resume.json (company and title must not change)" % key)
        elif key in base_jobs:
            b = base_jobs[key]
            for field in ("dates", "location"):
                if (j.get(field) or "") != (b.get(field) or ""):
                    fail("%s: %s changed from %r to %r" % (j.get("company"), field, b.get(field), j.get(field)))
        bullets, notes = j.get("bullets") or [], j.get("notes") or []
        if len(bullets) > 4:
            style("%s has %d bullets (4 at most)" % (j.get("company"), len(bullets)))
        for k, t in enumerate(bullets):
            lines.append(("%s bullet %d" % (j.get("company"), k + 1), t, nth(notes, k)))
        unnamed += check_impact_and_source(j, sections)
    if unnamed and not final:
        warn("%d bullet%s say which bank project they came from: end each note with (from: <project>)"
             % (unnamed, " doesn't" if unnamed == 1 else "s don't"))
    for i, s in enumerate(resume.get("skills") or []):
        text = "%s: %s" % (s.get("label"), " · ".join(s.get("items") or []))
        lines.append(("Skills %d" % (i + 1), text, nth(resume.get("skills_notes"), i)))
        if any("," in it and not re.search(r"\(.*,.*\)", it) for it in s.get("items") or []):
            warn("Skills %d: an item contains a comma; separate items with ' · '" % (i + 1))

    banned = re.findall(r'[Nn]ever use\s+"([^"]+)"', read(rules_path)) if rules_path else []
    for where, text, note in lines:
        for n in numbers_in(text):
            if n not in known_numbers:
                fail("%s: the number %s isn't in the experience bank: %s" % (where, n, text[:90]))
        if not note:
            style("%s: no red note (every line needs a grade and why)" % where)
        elif not re.match(r"^[SABCD]\b", note.strip()):
            style("%s: the red note doesn't start with a grade S/A/B/C/D: %s" % (where, note[:60]))
        if not where.startswith("Skills") and len(text) > 200:
            warn("%s: %d characters, may wrap to 3 lines; check the preview" % (where, len(text)))
        for phrase in banned:
            if phrase.lower() in text.lower():
                style('%s: uses "%s" (banned in resume-rules.md)' % (where, phrase))

    checks = [p for p in (".check.pdf", "check.pdf") if os.path.exists(os.path.join(folder, p))]
    finals = sorted(f for f in os.listdir(folder) if f.endswith(".pdf") and "ANNOTATED" not in f and "check" not in f)
    target = pdf_arg or (os.path.join(folder, checks[0]) if checks else (os.path.join(folder, finals[0]) if finals else None))
    if not target:
        fail("No exported PDF to check the page count (export the DRAFT to .check.pdf first)")
    else:
        n = page_count(target)
        if n != 1:
            fail("%s has %s pages (must be 1)" % (os.path.basename(target), n))

    brief_path = os.path.join(folder, "brief.json")
    if os.path.exists(brief_path):
        brief = json.loads(read(brief_path))
        if not (brief.get("summary") or "").strip():
            style("brief.json: no summary (the short job summary the tracker shows)")
        if not brief.get("screen"):
            style("brief.json: no screen table (what they screen on, your experience, match)")
    else:
        warn("No brief.json yet (grade the job before posting it to the tracker)")

    for kind, msg in problems:
        print("%s: %s" % (kind, msg))
    print("RESULT=%s" % ("FAIL" if any(k == "FAIL" for k, _ in problems) else "PASS"))


if __name__ == "__main__":
    main()
