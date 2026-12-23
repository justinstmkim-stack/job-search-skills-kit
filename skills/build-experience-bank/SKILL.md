---
name: build-experience-bank
description: >
  Use when someone wants to set up their job-search profile, run the intake interview, turn a resume into an
  experience bank, or add a fact ("add to my bank: …"). Writes the profile files every other job-search skill
  reads: who they are and what they want, every project with its facts and numbers, their base resume, and the
  rulebook that grows from their edits.
---

# Build the experience bank

The bank is the only source of resume facts, and mock interviews draw on it too. A tailored resume can only be as
specific as the bank, so this is where the time goes. It's the one part of the kit nobody can skip. Work in the person's job-search folder (it has `job-search.json`; see job-search-start). Setup can stop
and resume: check which `profile/` files already exist before redoing a part.

**Setup map.** While `job-search.json` has `"setup"` with `"finished": false`, this is **1. Intake** on the map. Show the map
when you start, with this step marked ▶ and "(you are here)"; job-search-start says how to draw it. Say that this is the
only step that needs them: after it, the agent does the rest. When it's done, add `"1. Intake"` to `setup.done`, set
`setup.current` to `"Tracker page"`, and go straight on (job-search-start step 5). Don't ask whether to continue.

## 1. Before the first question

Say this tip once, in one short paragraph, in your own words:

> Talk, don't type. Dictate your answers (the microphone button in your agent's app, or your computer's dictation: on
> a Mac press Fn twice, on Windows press Windows+H). Ramble like you're telling a friend; I'll pull out the facts and ask
> about anything missing. You'll say far more out loud than you'd type, and that detail is what makes your resume
> lines and interview answers specific.

Then ask for their current resume: a file (PDF, Word, Pages, text) or pasted text. Read it.

## 2. The interview

Work through [questions.md](questions.md) part by part, **3–5 questions per message**, skipping what the resume
already answers. Follow up when an answer has no scope or no outcome. Never fill a gap with a guess: an unknown stays
unknown.

**Always ask for the number.** When a project or resume bullet has no measured result, ask for one before moving on, and
show what you mean: "Did it change something you can put a number on? For example: reduced churn by 14%, cut onboarding
time by 3 weeks, raised pipeline conversion by 22%." Those are examples of the shape, never numbers to use.
- **They're not sure:** help them find it. What was it before and after? How much time, money, or how many people, tickets
  or steps? Who would know, or which dashboard or deck had it?
- **They have an estimate:** save it as they said it, marked as an estimate ("about 20%, their estimate"), and keep
  "about" on the resume.
- **There's no number:** save what changed instead (a launch, a decision, a process others still use) and move on. Ask
  once per project, don't press, and never suggest a figure for them to agree to.

## 3. Write the profile

Show each file's key points and ask "anything wrong or missing?" before moving on. Use the made-up examples in
`sample-profile/` (next to this file) for the shape of each one.

| File | From | What it holds |
|---|---|---|
| `profile/about-me.md` | Part 1 | Targets, level, years, where, work authorization, pay and contract, what they want next, draw, hard no's, positioning |
| `profile/experience-bank.md` | Parts 2–3 | One section per job, one subsection per project: role, what happened, scale, outcome (exact numbers and where they come from), who saw it, tags, impact A/B/C. Then methods and tools, and a **Don't claim** list |
| `profile/base-resume.json` | Resume + Part 5 | `header` (name, phone, email, location, portfolio, linkedin: only what they want on a resume), `summary`, `experience` [{company, dates, title, location, bullets}], `skills` [{label, items}], `education` {degree, rest}, `font` |
| `profile/resume-rules.md` | Part 5 | Start from the sample's rulebook, add their preferences. Banned phrases written as `- Never use "phrase" (why, date)` |
| `profile/interview-notes.md` | Part 4 | How they talk, favorite stories, weak spots to prepare |

Set `"name"` in `job-search.json` to their name.

`base-resume.json` notes: `dates` as written on their resume (`2022 - Present`); company, title, dates and location
are never changed by any later skill, so get them right now. Keep their current bullets: tailoring starts from them.

## 4. Adding facts later

"Add to my bank: …" → find the right job and project, add the fact with its number and source, and ask about anything
missing (role, scale, outcome). If it changes a "Don't claim" item, confirm first. Facts that come up elsewhere (an
edit in the tracker, an answer in a mock interview) are added the same way, only after the person confirms them.

## 5. When it's done

Tell them every resume line will come only from the bank, that it keeps growing (say "add to my bank: …" any time, and
mock interviews add to it). During setup, say that's all you need from them, and go straight on to the tracker page and the
first batch (job-search-start step 5) without asking. Otherwise offer the next thing: a scan, or a job link or post they
already have.
