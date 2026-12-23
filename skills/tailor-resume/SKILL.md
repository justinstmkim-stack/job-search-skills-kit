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

**Setup map.** During setup, this is part of the **First batch**, which run-job-search runs: don't show the map, don't ask anything,
and go straight on to the next step. Anything you're unsure of goes in the run's report. A question about missing
experience goes on that job's card (step 7).

## 0. Load context, every time

Read **`profile/resume-rules.md` first, in full**: it's the rulebook grown from the person's own edits, and it
overrides anything below. Then `profile/experience-bank.md` (the only source of facts), `profile/about-me.md`,
`profile/base-resume.json`, and the job's `brief.json`. If `profile/interview-notes.md` has "How I talk", read it for word
choice, so new lines sound like them. It's never a source of facts, and lines stay in resume style, not speech.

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
  lines.
- **No keyword matching.** Don't sprinkle the post's terms over the resume or swap them in for the person's words. Use a
  key term only where the bank shows they did that work, inside a line about what they did and what came of it (step 2).
- **One page.** Cut the lowest-graded line. Never shrink fonts or margins.

## 1. Grade the bank for this job

Grade every bank item against `brief.json`:
**S** proves 2+ of their top asks with real impact · **A** strong match to a top ask · **B** solid match ·
**C** partial (method or tool name only) · **D** weak, kept only so a job isn't empty · F no match (don't use).

A project's topic only counts if the post asks for that domain; otherwise only its methods, scope and influence count.

## 2. Check the post's key terms against the bank

Take the few terms that matter most for this role: the ones in its center of gravity and must-haves, not every noun. For
each one, look for the work in the bank, not just the word:

| The bank | Do this |
|---|---|
| Shows the work, in the same or other words | Use the post's term, in a line about that project |
| Shows something related, not the same | Describe what they really did, in its own words. Don't use the post's term |
| Shows nothing, or only lists it as a tool | Leave it out of the resume, list it as a gap, and **ask about it after** (step 7) |
| Lists it under **Don't claim** | Leave it out and list it as a gap. Don't ask again |

**Never hold a resume back for a missing term.** Make it from what the bank has now, then ask.

## 3. Choose and write the lines

Pick by **relevance × impact** (relevance follows `brief.json`'s `parse` order; impact A/B/C from the bank). A shipped
or company-level result beats a team-level or unshipped one. Within each job: biggest scope first, then what the
target level expects, then relevance. **At most 4 bullets per job.** Every bullet ends in an outcome. Prefer their
existing wording from `base-resume.json`; change only what the post needs. When the bank has a number for the result, use
it.

**Work key terms in naturally.** The term belongs in the sentence because it names what they did. Say the post stresses
rapid research, and the bank has two-day usability rounds that fed weekly releases:
- Bad: "Rapid research professional skilled in rapid research, usability testing and fast-paced environments."
- Good: "Ran rapid research in two-day rounds, so the checkout team could fix issues before each weekly release."

Once is usually enough. Read each line aloud: if the term could come out and nothing is lost, take it out.

**Summary, 2–3 lines, built from the screen table:** line 1 says who they are (title, years, domains, the partner teams
the post names). Lines 2–3 prove the post's top two screened asks where the fit is strong, one per line. Every line
must map to one of the top 3 asks; rewrite any generic line.

**Skills:** 2–4 lines of `label: items`, items separated by " · ", the ones this job cares about first, and only ones the bank supports.

**The 7-second check:** from the name, the first summary line and each job's first bullet alone, a recruiter should
know the title, level and fit.

**The skeptical hiring manager pass, every line:** Of what? For whom? How many? So what? Was it you? Name the thing
("2 checkout prototypes", not "2 prototypes"); make the outcome concrete; keep credit honest; swap jargon a recruiter
won't parse for plain words.

**Headline: only if they asked for one** (`headline` in `base-resume.json`, or a rule in the rulebook). Otherwise leave it out,
and don't suggest one per job. If they have one, keep what it explains (a change of field, open to relocating, a
restructuring) and adjust only the wording around it for this job, using bank facts.

## 4. Write `resume.json` in the job folder

Copy `profile/base-resume.json`, then change only `summary`, `headline` (one line, only if they
want one), each job's `bullets`, and `skills`. Never touch company, title, dates, location or education. Add:

- a red note per line, in this format:
  `"<GRADE> — JD: \"<the post's exact words>\" → <one plain sentence on how this line matches>"`
  in `summary_notes`, each job's `notes`, and `skills_notes` (same order as the lines);
- `annotation_key`: two lines, "Grades: S hits their top ask · A strong · B solid · C partial · D weak." and "Not
  covered anywhere: …" quoting the requirements they don't meet (or "none").

Optional: `font` (default Times New Roman), `font_size` (10–12, default 11), `spacing` (0–1, a little air when the page
ends short).

## 5. Build, export, check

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

## 6. Hand it over

- **With a tracker** (build-tracker): post it there for review (build-tracker explains how); it replaces the base
  resume the card showed. The person edits, comments and approves there; review-and-ship builds the final PDF and marks
  the job as submitted.
- **Without one:** show the whole resume in the chat with its red notes, and give the paths of the DRAFT and ANNOTATED
  files. Ask for changes; when they approve, review-and-ship makes the final PDF and marks the job as submitted.

Write `notes.md` in the job folder: grade, why, gaps, and 2–3 talking points for an interview.

## 7. Then ask about what's missing

Once the resume is made, look at the top asks it couldn't cover: the center of gravity and must-haves with nothing in the
bank. Ask about up to 3 of them, in one short message, and say the resume is ready either way: "Your resume for Acme is
ready. The job puts rapid research near the top, and I don't have any from you yet. Have you done it? Where, and what
changed because of it, with a number if you have one? I'll add it in."

- **Where to ask:** with a tracker, put it in the card's `agent_reply`, and say they can answer in the comment box for the
  whole resume and send it for revision, or answer in the chat. Without one, ask in the chat. In a run, don't wait: carry
  on with the other jobs, and list the questions in the report.
- **Say why it's worth answering,** in a few words: the resume can only use what's in the bank, and the answer helps every
  later job that asks for the same thing.
- **A yes:** add it to the bank with its project and result, then update this resume, and any other one still in review
  that wants the same thing. Keep their edits (review-and-ship step 2).
- **A no:** add it to **Don't claim**. The resume stays as it is.
- Ask about each thing once, even if several jobs want it. Lesser asks aren't worth a question: they stay listed as gaps.
- **In a test run** (`setup.profile` is `"sample"`), don't ask about Alex. Say in one line what you'd ask with their own
  information.
