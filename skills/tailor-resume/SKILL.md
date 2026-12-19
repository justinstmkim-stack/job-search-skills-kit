---
name: tailor-resume
description: >
  Use when someone wants a resume tailored to a specific job: "tailor my resume for this job", "make a resume for
  <company>", or for each pick in a job-search run. Builds a one-page resume using only facts from their experience
  bank, with a red note on every line saying which part of the post it answers and how strongly, then checks it.
---

# Tailor a resume (one job)

Work in the person's job-search folder (see job-search-start). `scripts/` below means the folder next to this file;
run the scripts by their full path from the job-search folder (`python3`, or `py` on Windows).

Needs `profile/experience-bank.md` and `profile/base-resume.json` (build-experience-bank), and the job's folder with
`post.md` and `brief.json` (grade-job). If the job hasn't been graded, do grade-job first.

**Setup map.** While `job-search.json` has `"setup"` with `"finished": false`, this is **3. Grade and tailor** on the map. Show the map
when you start, with this step marked ▶ and "(you are here)"; job-search-start says how to draw it, and the step names
are in `setup.steps`. When the first resume is made, add `"3. Grade and tailor"` to `setup.done`, move
`setup.current` to the next step, and show the map again.

## 0. Load context, every time

Read **`profile/resume-rules.md` first, in full**: it's the rulebook grown from the person's own edits, and it
overrides anything below. Then `profile/experience-bank.md` (the only source of facts), `profile/about-me.md`,
`profile/base-resume.json`, and the job's `brief.json`.

**If the pick is already in the tracker** (grade-job posts picks with the base resume), read its entry first. When it
has `resume_edit`, `line_comments` or `general_comment`, the person has started on the base resume: start from
`resume_edit`, keep every line they wrote unless a rule below forbids it (then say why in `agent_reply`), and apply
their comments as review-and-ship step 2 does. Posting the tailored card then replaces the base copy and clears those
fields, because they're now inside the tailored resume.

Rules that never bend:
- **Truth.** Every claim traces to a bank fact. Never invent a number, tool, title, scope or outcome. Respect every
  "Don't claim" item. Company context ("as sales grew to…") is never their result. A missing requirement is a gap,
  not a line.
- **Never copy the post's sentences.** The post says *what* to show; the words come from the bank and their approved
  lines. A key term from the post, once, where true, is fine.
- **One page.** Cut the lowest-graded line. Never shrink fonts or margins.

## 1. Grade the bank for this job

Grade every bank item against `brief.json`:
**S** proves 2+ of their top asks with real impact · **A** strong match to a top ask · **B** solid match ·
**C** partial (method or tool name only) · **D** weak, kept only so a job isn't empty · F no match (don't use).

A project's topic only counts if the post asks for that domain; otherwise only its methods, scope and influence count.

## 2. Choose and write the lines

Pick by **relevance × impact** (relevance follows `brief.json`'s `parse` order; impact A/B/C from the bank). A shipped
or company-level result beats a team-level or unshipped one. Within each job: biggest scope first, then what the
target level expects, then relevance. **At most 4 bullets per job.** Every bullet ends in an outcome. Prefer their
existing wording from `base-resume.json`; change only what the post needs.

**Summary, 2–3 lines, built from the screen table:** line 1 says who they are (title, years, domains, the partner teams
the post names). Lines 2–3 prove the post's top two screened asks where the fit is strong, one per line. Every line
must map to one of the top 3 asks; rewrite any generic line.

**Skills:** 2–4 lines of `label: items`, items separated by " · ", the post's terms first (only ones the bank supports).

**The 7-second check:** from the name, the first summary line and each job's first bullet alone, a recruiter should
know the title, level and fit.

**The skeptical hiring manager pass, every line:** Of what? For whom? How many? So what? Was it you? Name the thing
("2 checkout prototypes", not "2 prototypes"); make the outcome concrete; keep credit honest; swap jargon a recruiter
won't parse for plain words.

## 3. Write `resume.json` in the job folder

Copy `profile/base-resume.json`, then change only `summary`, `headline` (optional, one line: target title · 2–3
strengths), each job's `bullets`, and `skills`. Never touch company, title, dates, location or education. Add:

- a red note per line, in this format:
  `"<GRADE> — JD: \"<the post's exact words>\" → <one plain sentence on how this line matches>"`
  in `summary_notes`, each job's `notes`, and `skills_notes` (same order as the lines);
- `annotation_key`: two lines, "Grades: S hits their top ask · A strong · B solid · C partial · D weak." and "Not
  covered anywhere: …" quoting the requirements they don't meet (or "none").

Optional: `font` (default Times New Roman), `font_size` (10–12, default 11), `spacing` (0–1, a little air when the page
ends short).

## 4. Build, export, check

File names use the person's name with no spaces (`Resume_AlexRivera_…`):
```
python3 scripts/build_resume.py <job>/resume.json "<job>/Resume_<Name>_<Company>_DRAFT.docx"
python3 scripts/make_pdf.py "<job>/Resume_<Name>_<Company>_DRAFT.docx" "<job>/.check.pdf"
python3 scripts/build_resume.py <job>/resume.json "<job>/Resume_<Name>_<Company>_ANNOTATED.docx" --annotate
python3 scripts/make_pdf.py "<job>/Resume_<Name>_<Company>_ANNOTATED.docx" "<job>/Resume_<Name>_<Company>_ANNOTATED.pdf"
python3 scripts/check_resume.py <job>
```
- `make_pdf.py` uses what the computer has: Pages or Word on a Mac, Word on Windows, LibreOffice anywhere. It prints
  `PAGES=` and `TEXT=`, and on a Mac a `PREVIEW=` image. The DRAFT must be `PAGES=1`: if not, cut the lowest-graded
  bullet and rebuild. The ANNOTATED copy may run longer (it's for review only).
- If there's a preview image, look at it: no line wraps onto a third line, no line ends in a single orphan word.
- `NO_PDF_APP`: no app could make a PDF. Tell the person once how to get one (LibreOffice is free), and meanwhile they
  can open the DRAFT .docx in any word processor or Google Docs, save it as PDF to the path it printed, and you run
  `make_pdf.py --check <pdf>`.
- The first time on a Mac, macOS asks to let the terminal or agent control Pages or Word: tell them to click OK.
- `check_resume.py` must print `RESULT=PASS`. It fails on a number not in the bank, a changed company, title, date or
  location, more than 4 bullets for a job, a line without a graded red note, a page count other than 1, a missing job
  summary or screen table, or a phrase the rulebook bans. Fix and rebuild until it passes. If a FAIL can't be fixed
  truthfully, don't hide it: say why.

## 5. Hand it over

- **With a tracker** (build-tracker): post it there for review (build-tracker explains how); it replaces the base
  resume the card showed. The person edits, comments and approves there; review-and-ship builds the final PDF and marks
  the job as submitted.
- **Without one:** show the whole resume in the chat with its red notes, and give the paths of the DRAFT and ANNOTATED
  files. Ask for changes; when they approve, review-and-ship makes the final PDF and marks the job as submitted.

Write `notes.md` in the job folder: grade, why, gaps, and 2–3 talking points for an interview.
