---
name: add-job
description: Add one job the user found themselves - a pasted job post, a LinkedIn link, or a job ID - grade it, tailor a resume, and post it to the tracker for edit and approve. Use for "/add-job", "tailor for this job", or when the user pastes a post or a LinkedIn job link.
---

# Add a job by hand

Input: a full job post, a LinkedIn URL (the job ID is the `currentJobId=` value or the number in `/jobs/view/<id>`),
or a bare job ID. From pasted text, find the company, title, and location; ask only if the company or title truly
can't be found.

## 1. Get the post
- **LinkedIn link or ID:** `perl scripts/fetch_jd.pl data/runs/added <id>` (the logged-out public page). Keep its
  applicant count and post date.
- **Pasted text:** save it as `jd.md` with a header (`# <Title> — <Company>`, `- Location:`, `- URL:` if given,
  `- Posted:` / `- Applicants:` if known) and a `## Description` section with the text as pasted. Use a slug ID like
  `acme-senior-designer` when there's no LinkedIn ID.
- If `data/seen_jobs.tsv` already has the job, say so and reuse its folder.

## 2. Grade and tailor
Run the gates and the rough fit score from `.claude/skills/job-scan/SKILL.md` step 3. If a gate fails, say which one
and ask whether to tailor anyway. Then follow `.claude/skills/tailor-resume/SKILL.md` end to end.

## 3. Post it to the tracker
Write `tracker_meta.json` (company, role, grade, score, level, applicants, location, workplace, posted, job_url,
scan_date = today, rank 1, `source: "Added by you"`, `status: "review"`, why, gaps, jd_parse, jd_brief), then:
```bash
perl scripts/tracker_payload.pl <folder>
```
and write it to `suggestions/<job id>` (read it first and merge if it exists). Add the job to `data/seen_jobs.tsv` as
`tailored`.

## 4. Tell the user
The job summary, the top of the screened-on table (strong matches and gaps), the rough grade, and the tracker link
(`config/tracker.json`): "It's at the top of your picks: click a line to edit or comment, then Approve." Never apply
or contact anyone.
