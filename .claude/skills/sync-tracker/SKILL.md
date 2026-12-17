---
name: sync-tracker
description: Act on what the user did in the tracker - ship approved picks, apply line comments and general comments, record passes - and learn from their edits so the same note never comes back. Runs at the start of every job-scan; also use for "sync the tracker", "ship approved", or when a tracker comment arrives ("Approved: ship …", "Revise …").
---

# Sync the tracker

Read every `suggestions` doc whose `status` is `approved`, `changes_requested`, or `passed` (the address is in
`config/tracker.json`). The page saves the user's working copy as `resume_edit` as they type.

## Approved → ship
Follow `.claude/skills/ship-resume/SKILL.md` for each one. It builds from `resume_edit` and applies any comments
first. If a comment can't be applied truthfully, set `status: "review"` instead, with `agent_reply` saying why.

## Changes requested, or comments on a pick in review → revise
Comments come in two forms:
- `line_comments`: `{path: text}`. `s.<i>` = summary line i, `b.<job>.<i>` = bullet i of job `<job>` (index into
  `experience`), `k.<i>` = skills line i. Indexes point into `resume_edit` (or `resume` if there's no edit).
- `general_comment`: about the whole resume ("lead with the onboarding study", "less jargon in the summary").

Start from `resume_edit` (so their edits survive), apply each comment under every rule in tailor-resume (truth, one
page, two lines a bullet, the rulebook), rebuild the DRAFT and ANNOTATED copies, run `check_resume.py`, and re-upload
the red-line if assets are used. Then write both `resume` and `resume_edit`, clear `line_comments` and
`general_comment`, set `status: "review"`, and set `agent_reply` to a short list of what changed ("Applied 3
comments: …"). If a comment needs a fact the bank doesn't have, or is unclear, leave that line and ask in
`agent_reply`.

Re-read the doc right before writing (an open tracker tab may have saved newer edits) and merge.

## Passed
Set the job's row in `data/seen_jobs.tsv` to `passed`. Nothing else.

## Learn once (always)
For every edit or comment, decide: **one-off** (this job only) or **general** (a word they always swap, a phrase they
always cut, an order they always want, anything they say "again" about).
- General → add a dated rule to its section of `profile/resume_rules.md` (fix or delete any rule it contradicts). If
  it's a banned word or phrase, write it as `- Never use "phrase" (reason, date)` so `check_resume.py` enforces it.
- Apply it right away to every other pick still in review, so they never have to say it twice.
- New fact in an edit (a number, scope, or project not in the bank): ask the user to confirm it, then add it to
  `profile/experience_bank.md`.

## Report
One line per job: "<Company>: shipped → <path>", "<Company>: revised (3 comments)", or "<Company>: passed", plus any
new rule learned.
