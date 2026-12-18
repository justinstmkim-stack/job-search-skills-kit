---
name: review-and-ship
description: >
  Use when the person has reviewed picks in their tracker: "ship approved", "apply my tracker comments", a tracker
  note like "Approved: ship <Company>" or "Revise <Company>", or at the start of every job-search run. Builds the final
  one-page PDF from their edits, applies their comments, records passes, learns from their edits so the same note never
  comes back, and opens the job post so they can apply.
---

# Review and ship

Work in the person's job-search folder (see job-search-start). Needs a tracker (build-tracker) and tailor-resume's
scripts. Read `job-search.json` for the tracker kind:
- **local:** `python3 tracker/tracker.py …` (see build-tracker). Also read `tracker.py inbox --clear`: notes from the
  page ("Approved: ship …", "Revise …") are a nudge to look; always act on the entries' `status`, never on the note's
  wording alone.
- **Claude page:** the artifact database tools with the slug. A tracker comment that reaches you ("Approved: ship
  <Company> (suggestions/<id>)") means do it now, then reply in that comment's thread with the result.

**Setup map.** If `job-search.json` has `"setup"` with `"finished": false`, this is step 6 (Review and ship) of the setup map: start by showing the map with this step marked ▶ and "(you are here)" (the map and how to draw it are in job-search-start; the step names are in `setup.steps`), and when it's done, add 6 to `done` and show the map again with the next step current.

## 1. Find what to do

Read every `suggestions` entry whose `status` is `approved`, `changes_requested` or `passed`, and any in `review`
with `line_comments` or `general_comment`. The page saves the person's working copy as `resume_edit` as they type.

## 2. Comments → revise

`line_comments` is `{path: text}` (`s.<i>` summary line, `b.<job>.<i>` bullet, `k.<i>` skills line; indexes into
`resume_edit`, or `resume` if there's no edit). `general_comment` is about the whole resume.

Start from `resume_edit` so their edits survive, apply each comment under every tailor-resume rule (truth, one page,
two lines a bullet, the rulebook), rebuild the DRAFT and ANNOTATED copies, and run `check_resume.py`. Then write both
`resume` and `resume_edit`, clear `line_comments` and `general_comment`, set `status: "review"`, and set
`agent_reply` to a short list of what changed. If a comment needs a fact the bank doesn't have, or is unclear, leave
that line and ask in `agent_reply`. Re-read the entry right before writing (an open page may have saved newer edits)
and merge.

## 3. Approved → ship

If the pick still shows the base resume (`resume_source: "base"`: approved before it was tailored), tailor it first
(tailor-resume, starting from their `resume_edit`) so every line has a red note and passes the check, then ship.
Their wording stays; tell them in `agent_reply` if a line had to change and why.

1. **Their version.** Use `resume_edit` exactly (summary, bullets, skills). Apply any comments first (step 2); don't
   ship if one can't be applied. Skills typed with commas become items joined with " · ". If they added a fact that
   isn't in the bank, ask before shipping and add it once they confirm.
2. **Build the final PDF.** Copy their wording into the job's `resume.json`. The final file never carries the
   company's name (in its file name or PDF title), so recruiters see a plain resume. With tailor-resume's scripts:
   ```
   python3 scripts/build_resume.py <job>/resume.json "<job>/.export/Resume_<Name>.docx"
   python3 scripts/make_pdf.py "<job>/.export/Resume_<Name>.docx" "<job>/Resume_<Name>.pdf"
   python3 scripts/check_resume.py <job> --pdf "<job>/Resume_<Name>.pdf"
   ```
   One page, and the check passes (their wording wins over style warnings; flag a FAIL their edit caused). If it
   runs over a page, shorten their lowest-graded line **and tell them exactly what changed**. Never shrink fonts or
   margins.
3. **Show it and open the job.** Give the file path; send the file if you have a send-file tool; open its folder if
   you can (macOS `open -R <pdf>`, Windows `explorer /select,<pdf>`, Linux `xdg-open <folder>`). Open the job post
   in their browser so they can apply (`apply_url` if there is one, else `job_url`). **Never click Apply, fill in
   forms, upload files or submit anything.** In unattended runs, skip opening things; the tracker shows the path.
4. **Record.**
   - The pick: `status: "shipped"`, `shipped_at`, `final_pdf_path` (keep `resume_edit` as is).
   - Create or merge `applications/<id>`: stage `ready`, `origin: "agent"`, company, role, grade, applicants,
     job_url, workplace, `resume_file`, and one update `{"date": "<today>", "source": "agent", "text": "Resume
     ready"}`, appended to `updates` and also written as `last_update` (the same object, not a timestamp). Their
     "I applied" click, or the email check, moves it to `applied`.
   - `outcomes.tsv` in the job-search folder (create with the header
     `job_id	company	role	grade	shipped_on	resume_pdf	lead_lines	outcome	heard_on	notes`): one row, outcome
     `pending`, `lead_lines` = the first summary line's angle and each job's top bullet, as short labels.

## 4. Passed

Mark it passed in `search/seen.tsv` if find-jobs is in use. Nothing else.

## 5. Learn once (always)

For every edit or comment, decide: **one-off** (this job only) or **general** (a word they always swap, a phrase they
always cut, an order they always want, anything they say "again" about).
- General → add a dated rule to the right section of `profile/resume-rules.md` (fix or delete any rule it
  contradicts). A banned word or phrase is written as `- Never use "phrase" (why, date)` so the checker enforces it.
- Apply it right away to every other pick still in review, so they never have to say it twice.
- A new fact in an edit (a number, scope or project not in the bank): ask them to confirm it, then add it to
  `profile/experience-bank.md`.

## 6. Report

One line per job: "<Company>: shipped → <path>", "<Company>: revised (3 comments)", or "<Company>: passed", plus any
new rule learned.

## Watching for clicks (local page)

If the person is reviewing now and you can run a command in the background, run
`python3 tracker/tracker.py inbox --wait 900 --clear`. When it returns with a note, act on it (steps 1–6), then start
it again. Stop when they say they're done. If you can't wait in the background, they say "ship approved" when
they're done, or the next scheduled run picks it up.
