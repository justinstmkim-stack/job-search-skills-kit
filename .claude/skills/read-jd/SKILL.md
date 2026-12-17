---
name: read-jd
description: Read a job post section by section, weight each section by how much it predicts the hiring decision, and write (1) a structured parse that drives resume choices and (2) the short brief the tracker shows: a plain job summary, then what they screen on next to the user's evidence and match. Runs inside tailor-resume; also use for "what is this job really asking?" or "summarize this post".
---

# Read a job post

Posts mix four kinds of text: **what they'll screen on**, **what the work is**, **who they are**, and **legal
boilerplate**. Treat them differently. Many posts are long and padded; the goal is the few things a recruiter will
actually check.

## 1. Split into sections and weight them
Classify by what the text does, not its heading.

| Type | Typical headings | Weight | Used for |
|---|---|---|---|
| **Must-haves** | Requirements, Qualifications, What we're looking for, You have | **Highest** | The screen; gaps; key terms to use once where true |
| **Deliverables / success** | What you'll deliver, In 6 months, Success looks like | **High** | What the role is judged on; which lines lead |
| **Role summary** | About the role, The opportunity, the intro | **High for level and scope** | Level, scope, domain, contract or full-time, new team or established |
| **Responsibilities** | What you'll do, Day to day | **Medium** | Methods and activities; tiebreaks |
| **Preferred** | Nice to have, Bonus | **Low** | Tiebreaks only; never a big gap |
| **Company blurb** | About us, Our mission | **Context only** | Why-this-company angle |
| **Pay, benefits, EEO** | | **Ignore** (except pay and location rules) | Pay range, workplace rules |

- **A requirement repeated across sections** is the role's center of gravity. It drives the lead line.
- **Years and level** come from must-haves and the role summary, not just the title.
- **Hard filters** (location, on-site days, clearance, required degree or tool) go to watch-outs.
- **Buzzwords add no weight.** Translate them to plain words, then weight them by the section they're in.

## 2. Output A: `jd_parse` (drives resume choices)
Store it in the job's `tracker_meta.json`:
```json
"jd_parse": {
  "center_of_gravity": "Own research for small-business payments end to end",
  "must_haves": ["…plain words…"], "deliverables": ["…"], "responsibilities": ["…"], "preferred": ["…"],
  "level": "Senior IC", "hard_filters": ["Hybrid, Chicago, 3 days a week"],
  "keywords": ["mixed methods", "fintech", "presenting to leaders"]
}
```
Relevance order for picking lines: center of gravity > must-haves > deliverables > responsibilities > preferred.

## 3. Output B: `jd_brief` (what the user reads in the tracker)
```json
"jd_brief": {
  "summary": "A senior researcher for a bank's small-business payments product, hybrid in Chicago. You'd own studies end to end with product, design and data science, and share findings with product leadership. They want 5+ years, fintech or regulated-industry experience, and comfort presenting to senior leaders.",
  "snapshot": ["Senior UX Researcher (IC)", "Full-time", "Small-business payments", "Hybrid, Chicago"],
  "screen": [
    {"ask": "Own mixed-methods research end to end", "weight": "center", "fit": "strong",
     "evidence": "Late-invoice diary study + 24 interviews, led end to end"},
    {"ask": "5+ years of UX research", "weight": "must", "fit": "strong", "evidence": "6 years"},
    {"ask": "Fintech or regulated industry", "weight": "must", "fit": "strong", "evidence": "Northwind Pay, payments"},
    {"ask": "SQL", "weight": "preferred", "fit": "partial", "evidence": "Basic SQL only"}
  ],
  "success": ["Research roadmap for payments"],
  "methods": ["Discovery interviews", "Usability tests", "Surveys"],
  "nice": ["SQL", "B2B or small-business customers"],
  "watch": ["120 applicants"]
}
```
- **`summary`** (shown on top): 2–3 plain sentences about the job itself: what the role is and for which team,
  product or users; what the person will mostly do; any big condition (contract, on-site days, level, pay if stated).
  No fit judgment, no praise, no buzzwords from the post. Under ~70 words.
- **`screen`** (the table the user should rely on): every must-have plus the center of gravity, ordered by weight
  (`center` → `must` → `deliverable` → `preferred`). Each row pairs the ask with the user's `evidence` (a 3–10 word
  pointer to a bank fact, never a new claim) and `fit`: `strong` (a fact proves it), `partial` (related but not the
  same), or `gap` (missing; say so plainly).
- `snapshot`: 3–5 tags (real title and level, employment type, employer or client, product, team situation).
- `success`, `methods`, `nice`, `watch`: short tags, each under ~8 words, in the post's own terms.
