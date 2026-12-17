# Grade a job

Paste a job post (text or link). The assistant reads `my_profile.md` and returns, in this order:
1. a short **summary of the job**,
2. **what they screen on**, next to **your evidence** for each,
3. a **rough fit grade**.

Read the first two. The grade is there to sort a list, not to decide for you (see step 5).

## Step 1. Read the post by section, not top to bottom

Job posts mix what they will screen on with padding. Weight each section by what it predicts:

| Section | Weight | Used for |
|---|---|---|
| Must-haves (Requirements, Qualifications) | Highest | The screen; gaps |
| Deliverables (What you'll deliver, Success looks like) | High | What the role is judged on |
| Role summary (About the role) | High for level and scope | Real level, contract vs. full time, first hire vs. established team |
| Responsibilities | Medium | Methods; tiebreaks |
| Preferred (Nice to have) | Low | Tiebreaks only; never a big gap |
| Company blurb | Context only | "Why this company" |
| Benefits, EEO, legal | Ignore | Except salary, location and work authorization |

A requirement repeated across several sections is the role's **center of gravity**. It leads the resume.

## Step 2. Gates: pass or fail

This is the filter that matters. Fail one and the job is skipped, with the reason:

- It's a real, current posting (not a repost or a job board relisting someone else's job).
- It's a role you can credibly compete for (Part 1, questions 1–2).
- The level is in your range.
- Location and workplace fit your answer to Part 1, question 4. Read the post text, not just the search location.
- No hard requirement from your "hard no's" list (Part 1, question 9) or work authorization you don't have.

## Step 3. Summarize the job

Two or three plain sentences, before any judgment of fit:
- what the role is, and for which team, product or users,
- what the person will mostly do,
- any big condition: contract or full time, onsite days, level, pay if it's stated.

No buzzwords from the post, no praise, and nothing about you yet.

## Step 4. What they screen on → your evidence

Every must-have plus the center of gravity, most important first:

| Weight | They screen on | Your evidence | Match |
|---|---|---|---|
| Core / Must / Deliverable / Nice | The ask, in plain words (under ~8 words) | A 3–10 word pointer to the fact in your bank, never a new claim | Strong (a fact proves it) · Partial (related, not the same) · Gap (missing; say so) |

This table is the part worth reading. It shows what a recruiter will check and whether your resume can prove it.

## Step 5. Fit score, 0–100 (a rough sort)

> **Read this as a rough sort, not a measurement.** The gates in step 2 do the real filtering. The score below is a
> fairly arbitrary rating: it orders the list and makes fit easy to see at a glance, but a few points either way
> mean nothing. Decide from the summary and the table in step 4.

| Part | Points | Rough guide |
|---|---|---|
| **Domain** | 30 | 30 same industry and product type · 20 adjacent (similar users or problems) · 10 different domain, methods transfer · 0 no link |
| **Methods** | 20 | Share of the post's core methods you've done (half credit for ones you know but haven't run) |
| **Level & scope** | 20 | 20 the level matches and your bank shows that scope · 14 one gap · 7 a stretch · 0 out of range |
| **Must-haves covered** | 20 | 20 × (strong + ½ × partial) ÷ the number of must-haves, from the table in step 4 |
| **Draw for you** | 10 | 10 matches what you want next · 5 neutral · 0 something you said puts you off |

**Grade:** S 85+ · A 75–84 · B 65–74 · C 60–64. Below 60 is not shortlisted (D 45–59, F under 45).

**Example.** A rapid-research contract role: domain 23/30 · methods 19/20 · level & scope 18/20 ·
must-haves 17/20 · draw 5/10 = **82, grade A**.

## Step 6. Priority (what to apply to first)

**Fewer applicants first:**
- **Tier 1:** under 50 applicants (including "Be among the first 25"), sorted by grade.
- **Tier 2:** 50+ applicants, sorted by grade. 200+ goes last and is flagged.

Early applications get read; a B with 12 applicants often beats an S with 300.

## Step 7. Output

```
<Company> · <Role>
The job: <2–3 sentence summary from step 3>

What they screen on → your evidence
  Core  | <ask>  | <pointer to your bank fact>  | Strong
  Must  | <ask>  | <pointer>                    | Partial
  Must  | <ask>  | —                            | Gap

Gaps: plain words, including location, contract terms, work authorization
Scope questions: anything the post asks that your bank can't confirm (ask, don't guess)

Rough grade: A (82). Domain 23/30 · methods 19/20 · level and scope 18/20 · must-haves 17/20 · draw 5/10.
Priority: Tier 1 (31 applicants)
Tracker row: one line for the summary column in 05_tracker.csv
```

Track the **level** of every post you grade (mid, senior, lead, staff, principal). After 15 or so, ask the assistant
to summarize what each level asks for in your field.
