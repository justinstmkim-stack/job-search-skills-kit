---
name: tailor-resume
description: Tailor the user's one-page resume to one job post, using only facts from their experience bank. Produces a clean DRAFT .docx and an ANNOTATED copy with a red S–D note on every line, checks it, and prepares the tracker data. Runs for every pick job-scan shortlists; also use for "tailor for <job>" (see add-job for a pasted post or link).
---

# Tailor a resume (one job)

## 0. Load context, every time
Read **`profile/resume_rules.md` first, in full**: it is the rulebook grown from the user's own edits and comments,
and it overrides anything below. Then `profile/experience_bank.md` (the only source of facts), `profile/about_me.md`,
`profile/base_resume.json`, and `data/outcomes.tsv` if it exists.

Rules that never bend:
- **Truth.** Every claim traces to a bank fact. Never invent a number, tool, title, scope, or outcome. Respect every
  "Don't claim" item. Company context ("as sales grew to…") is never the user's result. A missing requirement is a
  gap, not a line.
- **Never copy the post's sentences.** The post says *what* to show; the wording comes from the bank and the user's
  approved lines. A key term ("mixed methods") once, where true, is fine.
- **One page.** Cut the lowest-graded line; never shrink fonts or margins.

## 1. Job folder
`jobs/<YYYY-MM-DD>_<Company>_<Role-slug>/` (ASCII, hyphens). Copy the post in as `jd.md` (from
`data/runs/*/jd/<id>.md`, or `perl scripts/fetch_jd.pl <folder> <id>` and rename the result to `jd.md`).

## 2. Read the post
Follow `.claude/skills/read-jd/SKILL.md`; store `jd_parse` and `jd_brief` in `tracker_meta.json`. A project's topic
only counts if the post asks for that domain; otherwise only its method, scope, and influence count.

## 3. Grade the bank and choose lines
Grade every bank item for this post:
- **S**: proves 2+ of their top asks with real impact · **A**: strong match to a top ask · **B**: solid match ·
  **C**: partial (method name only) · **D**: weak, kept only so a job isn't empty · F: no match (don't use).

Pick by **relevance × impact** (relevance follows `jd_parse`'s order; impact A/B/C from the bank). A shipped or
company-level result beats a team-level or unshipped one. Within each job: biggest scope first, then what the target
level expects (senior: owned an area and its outcomes; lead or staff: several teams, building a practice, leadership
influence), then relevance. **At most 4 bullets per job.** Every bullet ends in an outcome; skip process-only lines.
Prefer the user's existing wording from `base_resume.json` and approved lines; change only what the post needs.

**Summary (2–3 lines), built from `jd_brief.screen`:**
- Line 1: who they are (title, years, domains, the partner teams the post names).
- Lines 2–3: the post's top two screened asks where the fit is strong, one per line, each proved by a bank fact.
- Check: write the top 3 asks next to the summary lines. Every line must map to one; rewrite any generic line.

**Skills:** 2–4 lines of `label: items`, items separated by " · ", the post's terms first (only ones the bank supports).

**The 7-second check:** from the name, the first summary line, and each job's first bullet alone, a recruiter should
know the title, level, and fit for this role.

**The skeptical hiring manager pass, every line:** of what? for whom? how many? so what? was it you? Name the thing
("2 checkout prototypes", not "2 prototypes"); make the outcome concrete (flag "informed the roadmap"); keep credit
honest; swap jargon a recruiter won't parse for plain words.

## 4. Write `resume.json`
Copy `profile/base_resume.json`. Change only `summary`, `headline` (optional, one line: target title · 2–3 strengths),
each job's `bullets`, and `skills`. Never touch company, title, dates, location, or education.

A red note per line, in this format (no math or codes):
```
"<GRADE> — JD: \"<the post's exact words>\" → <one plain sentence on how this line matches>"
```
Put them in `summary_notes`, each job's `notes`, and `skills_notes` (same order as the lines).
`annotation_key` = 2 lines: (1) "Grades: S hits their top ask · A strong · B solid · C partial · D weak."; (2) "Not
covered anywhere: …" quoting the post's requirements the user doesn't meet (or "none").

## 5. Build, export, check
Name files with the user's name from the header, no spaces (`Resume_AlexRivera_…`):
```bash
osascript -l JavaScript scripts/build_resume.js <folder>/resume.json "<folder>/Resume_<Name>_<Company>_DRAFT.docx"
bash scripts/export_pdf.sh "<folder>/Resume_<Name>_<Company>_DRAFT.docx" "<folder>/.check.pdf"
osascript -l JavaScript scripts/build_resume.js <folder>/resume.json "<folder>/Resume_<Name>_<Company>_ANNOTATED.docx" --annotate
bash scripts/export_pdf.sh "<folder>/Resume_<Name>_<Company>_ANNOTATED.docx" "<folder>/Resume_<Name>_<Company>_ANNOTATED.pdf"
python3 -I scripts/check_resume.py <folder>
```
- The DRAFT must be `PAGES=1`; if not, cut the lowest-graded bullet and rebuild. The ANNOTATED copy may run longer.
- Look at the DRAFT preview png: no line wraps onto a third line; no line ends in a single orphan word.
- `check_resume.py` must print `RESULT=PASS`. Fix and rebuild until it does. Never post a draft that fails; if a FAIL
  can't be fixed truthfully, say why in `agent_reply`.

## 6. Record
Write `fit.md` (grade, why, gaps, 2–3 talking points for an interview). Set the job's row in `data/seen_jobs.tsv` to
`tailored`. Don't open files or ask questions here; job-scan and add-job handle delivery.
