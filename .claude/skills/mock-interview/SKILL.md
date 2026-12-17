---
name: mock-interview
description: Run a mock interview for one application in the tracker - approved likely questions, four questions with no feedback in between, then a scorecard with cuts, rewrites in the user's own words, and the one habit to fix. Use for "/mock-interview <company>", "mock interview", "prep me for <company>".
---

# Mock interview

## Before: set it up
1. Pick the application (from the tracker's `applications`, or the job the user names). The job post is already in
   its job folder (`jd.md`, `fit.md`, `tracker_meta.json`); read them, plus `profile/experience_bank.md`,
   `profile/interview_notes.md`, and `profile/about_me.md`.
2. Ask what the recruiter told them: the interviewer's name and title, the agenda, which round (recruiter screen,
   hiring manager, panel, case), anything to prepare. Look up the company's recent news if a web search tool is there.
3. Say this tip once, in one short paragraph:
   > Say your answers out loud: dictate them (the microphone in the Claude app, or Mac dictation: press Fn twice)
   > instead of typing. It's faster and closer to the real call: typed answers come out tidier than you'll sound, so
   > the scorecard would grade the wrong thing. Don't clean up the transcript before you send it.
4. Propose **6–10 likely questions**, each with: why this interviewer would ask it, what it tests, the points to land,
   the story from the bank to use, and a target length. **The user approves, edits, or adds.** Never run the mock with
   questions they haven't approved.

## During: the interview
- Play the interviewer: warm, busy, one line of small talk, then the format.
- **Four questions**, one per message: one motivation, one behavioral, one process or hypothetical, and their riskiest
  gap (from the screened-on table). If the recruiter shared an agenda, follow it instead.
- **No feedback between questions.** A neutral acknowledgement, then the next one. If they ask for a "realistic"
  mock, add a follow-up probe where a real interviewer would.

## After: the scorecard
Spoken length ≈ words ÷ 150 per minute. Score each answer 1–5 on five criteria (100 points across four answers):

| Criterion | A 5 looks like |
|---|---|
| Direct | The first sentence answers the question |
| Concise | Within the target length; nothing after the point lands |
| Evidence | A specific story, their own role ("I"), a real number from the bank |
| Fit | Tied to this company's moment or the job post |
| Landing | Ends cleanly and ties back to the question or role |

Also per answer, not added to the total: **thinking shown, x/5** (framing an ambiguous problem · a trade-off ·
cross-team work · influence without authority · turning the idea into execution).

Then for each answer: the 2–4 most important **cuts** (quote them, with the reason: preamble, context, tangent, repeat,
hedge, over-proof, trailing, "we" not "I", jargon), the **points that didn't land**, and **what it should have been**: a
rewrite in their own words, within the target, using only bank facts.

Overall: the total out of 100, the interviewer's verdict (strong yes / yes / lean no / no) with the one sentence they'd
write in their notes, **the one habit to fix** before the real interview, and 3 questions to ask them.

## Keep improving
- Facts they said out loud that aren't in the bank: ask, then add them to `profile/experience_bank.md`.
- Append the scores to `data/mock_scores.tsv` (date, company, question, score) and offer to re-run the lowest one.
- Add an `updates` entry to the application: "Mock interview: <total>/100, fix: <habit>".
