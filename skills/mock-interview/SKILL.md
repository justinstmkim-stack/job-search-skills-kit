---
name: mock-interview
description: >
  Use when someone wants to practice for an interview: "mock interview", "prep me for <company>", "run a recruiter
  screen with me". Agrees on likely questions first, asks four with no feedback in between, then gives a scorecard
  with cuts, rewrites in their own words using only their real facts, and the one habit to fix.
---

# Mock interview

Work in the person's job-search folder (see job-search-start) if there is one. Best with `profile/experience-bank.md`
and `profile/interview-notes.md`; without them, ask for their resume and use only what it says.

It runs on two things: the job's post and their experience bank. And it builds on itself. Each mock starts from what the
last ones showed, and what they say goes back into the bank, so the next mock and the next resume have more to work with.

**Setup map.** The mock interview is under "Anytime" on the setup map, not one of the setup steps. If setup isn't finished
(`job-search.json` has `"setup"` with `"finished": false`), show the map when you're done here, so they see where they
left off.

## Before: set it up

1. **The job.** From the tracker's applications or the job they name. Read the job folder if there is one
   (`post.md`, `brief.json`, `notes.md`); otherwise ask for the post.
   **Past mocks:** read `mock-scores.tsv` and `profile/interview-notes.md`. If there are any, say in one line what
   you're carrying over ("Last time the habit to fix was long openings, so I'll watch for that").
2. **The round.** Ask what the recruiter told them: the interviewer's name and title, which round (recruiter screen,
   hiring manager, panel, case, technical), the agenda, anything to prepare. Look up the company's recent news if you
   have a web search tool.
3. **Say this tip once**, in one short paragraph, in your own words:
   > Say your answers out loud: dictate them (the microphone in your agent's app, or your computer's dictation: Fn
   > twice on a Mac, Windows+H on Windows) instead of typing. It's faster and closer to the real call. Typed answers
   > come out tidier than you'll sound, so the scorecard would grade the wrong thing. Don't clean up the transcript.
4. **Likely questions.** Propose 6–10, each with: why this interviewer would ask it, what it tests, the points to land,
   the story from the bank to use, and a target length. **They approve, edit or add.** Never run the mock with
   questions they haven't approved.

## During: the interview

- Play the interviewer: warm, busy, one line of small talk, then the format.
- **Four questions**, one per message: one motivation, one behavioral, one process or hypothetical, and their riskiest
  gap (from the job's screen table). If the recruiter shared an agenda, follow it instead.
- **No feedback between questions.** A neutral acknowledgement, then the next one. For a "realistic" mock, add a
  follow-up probe where a real interviewer would.

## After: the scorecard

Spoken length ≈ words ÷ 150 per minute. Score each answer 1–5 on five criteria (100 points across four answers):

| Criterion | A 5 looks like |
|---|---|
| Direct | The first sentence answers the question |
| Concise | Within the target length; nothing after the point lands |
| Experience | A specific story, their own role ("I"), a real number from the bank |
| Fit | Tied to this company's moment or the job post |
| Landing | Ends cleanly and ties back to the question or role |

Also per answer, not added to the total: **thinking shown, x/5** (framing an ambiguous problem · a trade-off ·
cross-team work · influence without authority · turning the idea into execution).

Then for each answer: the 2–4 most important **cuts** (quote them, with the reason: preamble, context, tangent,
repeat, hedge, over-proof, trailing, "we" not "I", jargon), the **points that didn't land**, and **what it should
have been**: a rewrite in their own words (match "How I talk" in the interview notes, if it's there), within the target length, using only bank facts.

Overall: the total out of 100, the interviewer's verdict (strong yes / yes / lean no / no) with the one sentence
they'd write in their notes, **the one habit to fix** before the real interview, and 3 questions to ask the
interviewer.

## Keep improving (every time)

- **New facts → the bank.** List what they said that isn't in `profile/experience-bank.md` (a number, a result, a
  project, their exact role), ask if each is right, and add the ones they confirm. Say what it unlocks: "Your resume
  can use these from now on."
- **Better stories → the interview notes.** Save answers that landed (4 or 5), a rewrite they liked and the habit to fix
  in `profile/interview-notes.md`, dated, and replace what's out of date. The next mock reads it first.
- Append the scores to `mock-scores.tsv` in the job-search folder (date, company, question, score) and offer to re-run
  the lowest one. From the second mock on, show the total next to the last one.
- If the tracker has the application, add an `updates` entry: "Mock interview: <total>/100, fix: <habit>".
