---
name: grade-job
description: >
  Use when someone asks whether a job fits them, "what is this job really asking for?", "summarize this post",
  "should I apply?", or when find-jobs has candidates to sort. Reads the post section by section, applies pass/fail
  gates, gives a rough fit grade for sorting, and writes the short summary and "what they screen on → your experience"
  table that the tracker and the resume are built from.
---

# Grade a job

Work in the person's job-search folder (see job-search-start). Needs `profile/about-me.md` and
`profile/experience-bank.md`. Without them, grade against a pasted resume and say the grade is rougher; offer
build-experience-bank.

**Setup map.** During setup, this is part of the **First batch**, which run-job-search runs: don't show the map, don't ask anything,
and go straight on to the next step. Anything you're unsure of goes in the run's report.

**They left grading out** (`parts.grade` is false in `job-search.json`)? Do steps 1, 2 and 5 without the gates, score and
grade (leave `gates`, `score`, `grade` and `score_parts` out of `brief.json`), and never show a grade. The summary, the
table and `parse` are still needed: the resume is built from them. Every job they bring is a pick.

## 1. Get the post

- **From a find-jobs run:** the post is already saved at the candidate's `post_file`.
- **A link:** if find-jobs is installed, `python3 <find-jobs folder>/scripts/find_jobs.py post <url> --out <file>`
  (exit 5 = closed: say so and stop). Otherwise read the page with your web tool.
- **Pasted text:** save it as is.

Make the job folder `jobs/<YYYY-MM-DD>_<Company>_<Role>/` (today's date; ASCII, hyphens for spaces) and save the post
as `post.md` with this header (keep what's known):
```
# <Title> — <Company>
- URL: …
- Location: …
- Posted: …
- Applicants: …
## Description
<the post's text>
```
If this job already has a folder, reuse it.

## 2. Read it by section

Posts mix what they'll **screen on**, what the **work** is, who they **are**, and **boilerplate**. Weight by what the
text does, not its heading:

| Type | Typical headings | Weight |
|---|---|---|
| Must-haves | Requirements, Qualifications, What we're looking for | **Highest**: this is the screen |
| Deliverables, success | What you'll deliver, In 6 months, Success looks like | **High**: what the role is judged on |
| Role summary | About the role, the intro | **High** for level, scope, domain, contract or full-time |
| Responsibilities | What you'll do, Day to day | Medium |
| Preferred | Nice to have, Bonus | Low: tiebreaks, never a big gap |
| Company blurb | About us, Our mission | Context only |
| Pay, benefits, EEO | | Ignore, except pay and location rules |

A requirement repeated across sections is the role's **center of gravity**. Years and level come from the must-haves
and summary, not just the title. Buzzwords add no weight: translate them to plain words.

## 3. Gates (pass or fail; one fail and it's skipped, with the reason)

**Be generous here.** People don't need to match every requirement to apply: posts often describe an ideal candidate. A
missing tool, skill, method or industry, or being a year or two short, is a gap to show in the table, never a reason to
skip. When a gate is a close call, it passes, with the doubt in `watch`.
- **Real:** not a relist on behalf of another company, not a job already seen.
- **Role:** one of their targets or a close neighbor (`about-me.md`).
- **Level:** within their levels or close, judged from years and scope in the post. Skip only a clear mismatch, such as an
  internship or a director role for a mid-level person.
- **Location:** on-site or hybrid near a city they listed, or remote open to their country. Read the post, not just
  the location field. If the post never says, that's not a fail: keep it, put "location not listed" in `watch`, and
  leave it to them.
- **No hard blocker:** only what they truly can't get around: a license, clearance or work authorization the job can't be
  done without, a required degree with no "or equivalent experience", or anything in their hard no's.

## 4. Rough fit grade (for sorting only)

Score 0–100: **domain 30 · skills and methods 20 · level and scope 20 · must-haves covered 20 · draw 10**.
Grade **S** 85+ · **A** 75–84 · **B** 65–74 · **C** 60–64 · **D** 45–59 · **F** under 45. Picks are S to B; C and D are
near misses.

Score must-haves by how many they cover, with part credit for related experience. Don't expect all of them: covering
most is a strong match. Never hide a gap to lift the grade.

Say this plainly whenever a grade comes up: the points inside each part are a judgment call, a few points either way
mean nothing, and the grade only decides the order. The table in step 5 is what to rely on.

## 5. Write `brief.json` in the job folder

```json
{
  "job_id": "gh-acme-123", "company": "Acme", "role": "Senior Product Designer", "level": "Senior IC",
  "url": "…", "apply_url": "…", "location": "Austin, TX", "workplace": "hybrid", "posted": "2026-12-15",
  "applicants": "", "pay": "$150,000–$180,000", "found_via": "Company careers page",
  "gates": "pass", "score": 78, "grade": "A", "score_parts": {"domain": 24, "skills": 16, "level": 16, "must": 15, "draw": 7},
  "why": "One plain sentence: the strongest reason it fits.",
  "gaps": "One plain sentence: the biggest gap, or none.",
  "summary": "2–3 plain sentences about the job itself.",
  "snapshot": ["Senior Product Designer (IC)", "Full-time", "Payments app", "Hybrid, Austin"],
  "screen": [
    {"ask": "Own end-to-end design for a product area", "weight": "center", "evidence": "Led checkout redesign end to end", "fit": "strong"},
    {"ask": "5+ years of product design", "weight": "must", "evidence": "6 years", "fit": "strong"},
    {"ask": "Fintech experience", "weight": "must", "evidence": "Payments at Northwind", "fit": "strong"},
    {"ask": "Motion design", "weight": "preferred", "evidence": "None in the bank", "fit": "gap"}
  ],
  "success": ["…"], "methods": ["…"], "nice": ["…"], "watch": ["3 days a week in office"],
  "parse": {"center_of_gravity": "…", "must_haves": ["…"], "deliverables": ["…"], "responsibilities": ["…"],
            "preferred": ["…"], "hard_filters": ["…"], "keywords": ["…"]},
  "base_notes": {
    "summary_notes": ["A — JD: \"own end-to-end design\" → Led the checkout redesign end to end."],
    "experience_notes": [["S — JD: \"…\" → …", "B — JD: \"…\" → …"], ["C — JD: \"…\" → …"]],
    "skills_notes": ["B — JD: \"…\" → …"],
    "annotation_key": ["Grades: S hits their top ask · A strong · B solid · C partial · D weak.", "Not covered anywhere: …"]
  }
}
```
- `job_id`: the find-jobs id, or a short slug (`acme-senior-designer`) for a pasted post.
- `summary`: what the role is, for which team or product; what the person would mostly do; any big condition
  (contract, on-site days, level, pay if stated). No fit judgment, no praise, no buzzwords. Under ~70 words.
- `screen`: **6 rows at most**, so it reads at a glance. The center of gravity first, then the must-haves that
  decide the screen, most important first (`center` → `must` → `deliverable` → `preferred`). Merge asks that one fact
  answers into one row, and leave out boilerplate (work authorization, "degree or equivalent") unless it's a real
  blocker. Keep the biggest gap in the six even if it's a deliverable; the full list stays in `parse`. `evidence` is a
  3–10 word pointer to a bank fact, never a new claim. `fit`: `strong` (a fact proves it), `partial` (related, not the
  same), `gap` (missing; say so plainly).
- `snapshot`, `success`, `methods`, `nice`, `watch`: short tags in the post's own terms.
- `parse.keywords`: the few terms that matter most for this role, most important first, from the center of gravity and
  must-haves. Not every term in the post.
- `parse` drives the resume: relevance order is center of gravity > must-haves > deliverables > responsibilities >
  preferred.
- `base_notes` (picks only): a red note for **every line of `profile/base-resume.json` as it is**, so the tracker can
  show the base resume marked up against this post before it's tailored. Same format and grades as tailor-resume (without
  `(from: …)`, since these are their own lines):
  `"<GRADE> — JD: \"<the post's exact words>\" → <one plain sentence on how this line matches>"`, in line order
  (`summary_notes`; `experience_notes`, one list per job, one note per bullet; `skills_notes`). A line that answers
  nothing in the post gets `"D — JD: none → <what it shows instead>"`, so weak lines stand out. `annotation_key`:
  the grades line and "Not covered anywhere: …" quoting the asks no line meets (or "none").
- A skipped job only needs the header fields, `gates` ("fail: location"), and `why`.

## 6. Post picks to the tracker

**They chose a page and it isn't built yet** (`parts.page` isn't false, `tracker.mode` is `"none"`)? Setup normally builds
it right after the intake. If it's missing, build it now with build-tracker, without asking, then post. A `job-search.json`
with no `setup` means they only wanted a grade: offer the page instead of building it. No picks in the first batch? Post
the closest near miss anyway, with its grade, so they see how the page works.

If there's a tracker (`job-search.json` → `tracker.mode`), post each pick (S to B) right away, before any tailoring,
so the person can read it and start editing: local, `python3 tracker/tracker.py card <job folder> --rank N`; Claude
page, as in build-tracker 2b. With no tailored resume yet, the card carries their base resume
(`profile/base-resume.json`) with the red notes from `base_notes`, marked "Base resume" on the page. tailor-resume later
replaces it with the red-line version, starting from their edits. They can also approve the base resume as it is; then
that exact resume becomes the PDF. Near misses (C, D) and skipped jobs aren't posted.

## 7. Tell the person

Say "your experience", never "evidence", in anything they read. `evidence` is only a field name in `brief.json`.

One job: the summary, the top of the screen table (strong matches and gaps), the grade with the "rough sort" caveat,
the link to their page if the job is on it, and the next step (tailor-resume, or skip). Many jobs (from a run): a table sorted by grade,
then fewest applicants if known, then newest: grade, role and link, company, where, posted, one-line why, main gap. Then
counts of skipped jobs by gate.
