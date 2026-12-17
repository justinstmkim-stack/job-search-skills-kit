---
name: job-scan
description: Scan LinkedIn for new roles that match the user's profile, grade each one, tailor a resume for every pick, post the picks to the tracker, check the inbox, and report. Use for "run the job scan", "any new jobs?", or the scheduled morning and afternoon runs.
---

# Job scan → tailored picks in the tracker

Work from the kit folder. Don't ask questions mid-run; this often runs unattended. If `profile/experience_bank.md` or
`config/tracker.json`'s `url` is missing, stop and say setup isn't finished (`.claude/skills/setup/SKILL.md`).

## 0. Act on the user's tracker decisions first
Follow `.claude/skills/sync-tracker/SKILL.md`: ship approved picks, revise commented ones, record passes.

## 1. Search
```bash
perl scripts/search.pl
```
The last line printed is the path to `candidates.tsv`. 0 new candidates → skip to step 6.
- `PARTIAL: …` (LinkedIn slowed it down, or it hit the time limit): carry on with what it found and say so in one
  line. The next scan's time window catches up. Never re-run the search in the same scan.
- It refuses to start because another search is running: don't wait or kill it; skip to step 6 and say so.

The script already drops postings that aren't real and lists them in `dropped_not_real.tsv`: reposts (an old job ID
with a fresh date), job-board relists of another company's job, and the same role under a new ID.

## 2. Fetch the job posts
```bash
perl scripts/fetch_jd.pl data/runs/<stamp>/jd <id> <id> ...
```
Up to `max_jd_fetches_per_run`, newest first (about 3–5 seconds each; run it in the background past ~20).

## 3. Grade every job
Read `profile/about_me.md`, `profile/experience_bank.md`, and `profile/resume_rules.md`, then every `jd/<id>.md`.

**Gates (pass/fail; one fail → skipped, with the reason).** This is the filter that does the real work:
- A real posting (skip it if the text says it's listed on behalf of another company, or it's a job already seen).
- A role the resume can credibly compete for: the user's target roles or close neighbors (`about_me.md`).
- The right level: the levels in `about_me.md` (read years and scope in the post, not just the title).
- Location works: on-site or hybrid within `radius_miles` of a listed city, or remote open to their country. Read
  the post's text, not just the search location.
- No hard requirement they can't meet (a required degree, license, clearance, tool, or skill the bank doesn't
  support, or anything in their hard no's).

**Fit score 0–100 (rough, for sorting only):** domain 30 · methods/skills 20 · level and scope 20 · must-haves covered
20 · draw for the user 10. Grade: **S** 85+ · **A** 75–84 · **B** 65–74 · **C** 60–64 · below
`fit_threshold_for_shortlist` (60) not shortlisted (D 45–59, F under 45). Points within each part are a judgment call;
a few points either way mean nothing. Say so if the user asks about a score.

**Priority = fewer applicants first.** From each post's `Applicant count` / `Under 50 applicants` lines: Tier 1, under
`prioritize_under_applicants` (50) applicants, sorted by grade; then Tier 2, 50+, sorted by grade; "200+" last and
flagged. This order drives the shortlist, the report, and which jobs get tailored first.

## 4. Shortlist file
`data/shortlists/<stamp>.md`: a table of shortlisted jobs (grade, role linked to the post, company, where and type,
posted, applicants, why it fits, gaps), then near misses (C and D with one reason each), then skipped jobs by reason.
Append every evaluated job to `data/seen_jobs.tsv` (create it with the header
`id	date_seen	status	fit	company	title	url`; status `shortlisted` or `skipped`).

## 5. Tailor every pick and post it to the tracker
For each shortlisted job in priority order, up to `max_tailor_per_run`, follow
`.claude/skills/tailor-resume/SKILL.md` (it runs read-jd, builds the DRAFT and ANNOTATED resumes, and runs the check).
Jobs past the cap stay `shortlisted`; say so in the report.

Post each pick (this is how the user reviews and approves):
1. Upload the red-line PDF (`…_ANNOTATED.pdf`) to the tracker as an asset with the artifact tools, if asset upload
   is available; keep the returned url as `annotated_pdf_url`. Skip this if it isn't available: the tracker shows the
   resume lines and notes from the data anyway.
2. Write `<job folder>/tracker_meta.json`: company, role, grade, score, applicants, location, workplace (remote |
   hybrid | onsite, only if the post says), posted, job_url, why, gaps, scan_date, rank (priority order), level,
   `status: "review"`, `jd_brief`, `jd_parse`, and `annotated_pdf_url` if any.
3. `perl scripts/tracker_payload.pl <job folder>` → `tracker_suggestion.json`, then write it to the tracker as
   `suggestions/<LinkedIn job id>` (read it first; if it exists, keep the user's `resume_edit`, comments and status).

Also write `scans/<stamp>`: `run_at`, `label` ("Dec 16, 8:31 AM"), `scanned`, `new_real`, `picks`,
`dropped_not_real`, and `near_misses` [{grade, applicants, role, company, url, note}], so the tracker shows the run even
with no picks.

## 6. Housekeeping
- **Inbox:** follow `.claude/skills/inbox-check/SKILL.md` if Gmail is connected (read-only).
- In `data/outcomes.tsv`, list `pending` rows shipped 21+ days ago so the user can say what happened.

## 7. Report (in chat)
1. **Ranked overview** in priority order: every pick and near miss in one table (grade, applicants, role + link,
   company, where and type, posted, one-line why, main gap). Then one line counting what was dropped as not real and
   one line counting skipped jobs by reason.
2. **Point to the tracker** (`config/tracker.json` url): "Your picks are there: read the job summary and what they
   screen on, click any resume line to edit or comment, then Approve, Send back, or Pass."
3. What step 0 did: picks shipped (with file paths), revised, or passed.
4. **Inbox**: stage changes, and anything the user must act on (a reply owed, an interview coming up).
5. If a push-notification tool is available and there are picks: "<K> new matches. Top: <role> at <company>
   (<grade>). Ready to review."
