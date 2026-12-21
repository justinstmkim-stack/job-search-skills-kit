# Tracker data

The page and the skills share one data shape, whether it's stored as files (local page) or in a Claude page's
database. Entries are JSON objects at `<collection>/<id>`. IDs: letters, numbers, `.`, `_`, `-`.

Read an entry before changing it, and change only the fields you mean to (merge). Never overwrite what the person
wrote: `resume_edit`, `line_comments`, `general_comment`, `notes`, or a stage they set themselves.

## `suggestions/<job id>`: picks (base resume until tailored, then the red-line resume)

| Field | Written by | What |
|---|---|---|
| company, role, level, grade, score, applicants, location, workplace, posted, pay, job_url, apply_url, why, gaps, source, scan_date, rank | agent | Job info (`tracker.py card` fills these from `brief.json`) |
| `jd_brief` | agent | `summary`, `snapshot`, `screen` [{ask, weight, evidence, fit}] (6 rows at most), `success`, `methods`, `nice`, `watch` |
| `jd_parse`, `jd_text` | agent | The parsed post and its description text |
| `header` | agent | Name and contact line, education |
| `resume_source` | agent | `base` (the base resume with grade-job's `base_notes`, not tailored yet) or `tailored`. Posting a tailored card over a `base` one clears `resume_edit`, `line_comments` and `general_comment`: tailor-resume has already folded them in |
| `resume` | agent | `headline`, `summary`, `summary_notes`, `experience` [{company, dates, title, location, bullets, notes}], `skills`, `skills_notes`, `annotation_key` |
| `status` | both | `review` → `changes_requested` / `approved` / `passed` (page); `shipped` (agent) |
| `resume_edit` | page | The person's working copy, saved as they type. Ship from this |
| `line_comments` | page | `{path: text}`: `s.<i>` summary line i, `b.<job>.<i>` bullet i of job `<job>`, `k.<i>` skills line i |
| `general_comment` | page | A comment about the whole resume |
| `agent_reply` | agent | What the agent changed, or the question it needs answered |
| `final_pdf_path`, `shipped_at`, `shipped_via`, `job_folder`, `draft_docx_path` | agent | Files, and when the final PDF was exported |
| `applied_self` | page | They sent it themselves and said so on the page |

## `applications/<job id>`: one per application

| Field | What |
|---|---|
| company, role, grade, applicants, job_url, workplace | Job info |
| `stage` | `ready` (Ready to apply), `applied` (**Submitted**), `screen`, `interview`, `final`, `offer`, `rejected`, `no_response`, `withdrawn`. Exporting the final PDF sets `applied`; `ready` means they said it isn't sent yet |
| `applied_on`, `next_follow_up`, `follow_up_note` | Dates (YYYY-MM-DD), and what's owed ("pick a time by Friday"), shown next to the follow-up date |
| `source`, `origin` | Where it came from; `origin` is `agent` (a pick) or `own` (they applied on their own) |
| `resume_file` | The PDF that was sent |
| `last_update`, `updates` | Each update is an object, `{"date": "YYYY-MM-DD", "source": "agent" \| "email" \| "you", "text": "…"}`. `updates` is the history, newest last; `last_update` is a copy of the newest entry (the whole object, never just a date: the page shows it as "AGENT · Dec 18 · PDF exported, marked as submitted") |
| `notes` | The person's own notes. Never overwrite |

The job id for an application is the same as its pick's, so the two stay linked. For jobs found elsewhere, use a
short slug like `acme-senior-designer`.

## `scans/<stamp>`: one per run

`run_at`, `label` ("Dec 16, 8:31 AM"), `scanned`, `new_real`, `picks`, `dropped_not_real`, and `near_misses`
[{grade, applicants, role, company, url, note}]. The page shows the latest run even when it found nothing.

## `meta/inbox`: the email check

`last_checked_at`, `last_changes` [short lines], and `seen`: `{"<thread id>": "<id of its newest message>"}` for the
threads already handled, so a new message in an old thread still counts as new. track-applications writes it; a Claude
page also writes it when it checks Gmail itself.

## `meta/settings`: what the page needs to know

`schedule`: when scans run by themselves, in plain words ("8:30 AM and 2:30 PM"), or `""`. run-job-search writes it.

`batch`: `"running"` while the first batch is being made during setup, so the empty page says so; otherwise `""`.

## Without a page: `applications.md`

One Markdown table in the job-search folder, newest first. Stages use the page's words: Ready to apply, Submitted,
Recruiter screen, Interviewing, Final round, Offer, Rejected, No response, Withdrawn.

```
| Company | Role | Grade | Stage | Submitted | Follow up | Last update | Link |
|---|---|---|---|---|---|---|---|
```
