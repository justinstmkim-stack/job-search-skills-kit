---
name: review-and-ship
description: >
  Use when the person has reviewed a resume, in their tracker or in the chat: "ship approved", "approve it", "apply my
  tracker comments", a tracker note like "Approved: ship <Company>" or "Revise <Company>", "I haven't sent that one
  yet", or at the start of every job-search run. Builds the final PDF from exactly what they approved, marks the job as
  submitted, applies their comments, records passes, learns from their edits so the same note never comes back, and
  opens the job post so they can apply.
---

# Review and ship

Work in the person's job-search folder (see job-search-start). Needs tailor-resume's scripts. Read `job-search.json`
for where they review (`tracker.mode`):
- **local:** `python3 tracker/tracker.py …` (see build-tracker). Also read `tracker.py inbox --clear`: notes from the
  page ("Approved: ship …", "Revise …") are a nudge to look; always act on the entries' `status`, never on the note's
  wording alone.
- **Claude page:** the artifact database tools with the slug. A tracker comment that reaches you ("Approved: ship
  <Company> (suggestions/<id>)") means do it now, then reply in that comment's thread with the result.
- **none:** they review in the chat. Show the resume, take their edits as they say them (or their own pasted version),
  and treat "approve" or "looks good, ship it" as Approve. The steps below are the same, with the job's `resume.json`
  in place of the tracker entry and `applications.md` in place of `applications/<id>` (its columns are in
  build-tracker's data-format.md).

**Setup map.** While `job-search.json` has `"setup"` with `"finished": false`, this is **4. Review** on the map. When their
first approval or pass is handled, add `"4. Review"` to `setup.done` and show the map once more: setup is finished
(job-search-start says what to offer next).

## 1. Find what to do

Read every `suggestions` entry whose `status` is `approved`, `changes_requested` or `passed`, and any in `review`
with `line_comments` or `general_comment`. The page saves the person's working copy as `resume_edit` as they type.

## 2. Comments → revise

**Their comment answers a question about their experience** (`agent_reply` asked it, tailor-resume step 7)? Add a yes to
`profile/experience-bank.md` with its project and result, then work it into the resume as below. Add a no to **Don't
claim** and leave the resume as it is. More detail on a project they already had (a number, what changed, what they
drove) goes on that project; so does "no number, asked <date>", so it isn't asked again. If a yes has no detail (where, what changed), ask for it in `agent_reply`.

`line_comments` is `{path: text}` (`s.<i>` summary line, `b.<job>.<i>` bullet, `k.<i>` skills line; indexes into
`resume_edit`, or `resume` if there's no edit). `general_comment` is about the whole resume.

Start from `resume_edit` so their edits survive, apply each comment under every tailor-resume rule (truth, one page,
two lines a bullet, the rulebook), rebuild the DRAFT and ANNOTATED copies, and run `check_resume.py`. Then write both
`resume` and `resume_edit`, clear `line_comments` and `general_comment`, set `status: "review"`, and set
`agent_reply` to a short list of what changed. If a comment needs a fact the bank doesn't have, or is unclear, leave
that line and ask in `agent_reply`. Re-read the entry right before writing (an open page may have saved newer edits)
and merge.

## 3. Approved → PDF → submitted

Approving means "use exactly this". Build the PDF from the version they approved, even when it's still their base resume
(`resume_source: "base"`). Don't tailor or reword anything here: that happens before they approve, or when a comment
asks for it.

1. **Their version.** Use `resume_edit` exactly, or `resume` if they changed nothing (summary, bullets, skills). Apply
   any comments first (step 2); don't ship if one can't be applied. Skills typed with commas become items joined with
   " · ". If they added a fact that isn't in the bank, ask before shipping and add it once they confirm.
2. **Build the final PDF.** Write that version into the job's `resume.json` (for a base resume, the whole approved
   resume, header and education included). The final file never carries the company's name (in its file name or PDF
   title), so recruiters see a plain resume. With tailor-resume's scripts:
   ```
   python3 scripts/build_resume.py <job>/resume.json "<job>/.export/Resume_<Name>.docx"
   python3 scripts/make_pdf.py "<job>/.export/Resume_<Name>.docx" "<job>/Resume_<Name>.pdf"
   python3 scripts/check_resume.py <job> --final --pdf "<job>/Resume_<Name>.pdf"
   ```
   `--final` fails only on facts and the page count; the rest are warnings, because their wording wins. If it runs a
   line or two over the page, shorten the lowest-graded line **and tell them exactly what changed**; never shrink fonts
   or margins. If it runs further over (a base resume can), don't cut it yourself: set `status: "review"` and ask in
   `agent_reply` whether to tailor it down to one page or which lines to drop. Two pages are fine if they say so.
3. **Show it and open the job.** Give the file path; send the file if you have a send-file tool; open its folder if
   you can (macOS `open -R <pdf>`, Windows `explorer /select,<pdf>`, Linux `xdg-open <folder>`). Open the job post
   in their browser so they can apply (`apply_url` if there is one, else `job_url`). **Never click Apply, fill in
   forms, upload files or submit anything.** In unattended runs, skip opening things; the tracker shows the path.
4. **Mark it submitted.** Exporting the PDF is what marks a job as submitted.
   - **Local page:** `python3 tracker/tracker.py ship <id> --pdf "<job>/Resume_<Name>.pdf"` does all of it.
   - **Claude page:** write the same fields. The pick: `status: "shipped"`, `shipped_via: "agent"`, `shipped_at`,
     `final_pdf_path` (keep `resume_edit` as is). `applications/<id>` (create or merge): stage `applied`, `applied_on`
     today, `next_follow_up` in 7 days, `origin: "agent"`, company, role, grade, applicants, job_url, workplace,
     `resume_file`, and one update `{"date": "<today>", "source": "agent", "text": "PDF exported, marked as
     submitted"}`, appended to `updates` and also written as `last_update` (the same object, not a timestamp). If the
     application is already at a later stage (a screen, an interview), leave its stage and dates alone.
   - **No page:** add or update its row in `applications.md`: Submitted, today, follow up in 7 days.
   - `outcomes.tsv` in the job-search folder (create with the header
     `job_id	company	role	grade	shipped_on	resume_pdf	lead_lines	outcome	heard_on	notes`): one row, outcome
     `pending`, `lead_lines` = the first summary line's angle and each job's top bullet, as short labels.

   Then say it plainly: "Your PDF is ready and <Company> is marked as submitted. Upload it on their page. If you decide
   not to send it yet, click Not submitted yet, or tell me."

**"I haven't sent it yet"** (or the Not submitted yet button, which does this itself): put the application back to
stage `ready`, clear `applied_on` and `next_follow_up`, and add an update "Not submitted yet" (source `you`). When they
do send it: stage `applied`, today's date, follow up in 7 days.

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

One line per job: "<Company>: PDF ready, marked submitted → <path>", "<Company>: revised (3 comments)", or "<Company>: passed", plus any
new rule learned.

## Watching for clicks (local page)

If the person is reviewing now and you can run a command in the background, run
`python3 tracker/tracker.py inbox --wait 900 --clear`. When it returns with a note, act on it (steps 1–6), then start
it again. Stop when they say they're done. If you can't wait in the background, they say "ship approved" when
they're done, or the next scheduled run picks it up (if they have a schedule).
