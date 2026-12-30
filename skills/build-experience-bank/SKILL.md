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

Say two tips first, once each, one short paragraph per tip, in your own words:

> Put in as much of your experience as you can. I build every resume by matching your bank to the job description, so a
> project, result or number you leave out can't be used, even when a job asks for exactly that. Small projects count too.

> Talk, don't type. Dictate your answers (the microphone button in your agent's app, or your computer's dictation: on
> a Mac press Fn twice, on Windows press Windows+H). Ramble like you're telling a friend; I'll pull out the facts and ask
> about anything missing. You'll say far more out loud than you'd type, and that detail is what makes your resume
> lines and interview answers specific.

Then ask for their current resume: a file (PDF, Word, Pages, text) or pasted text. Read it.

**In the same message, suggest sharing a time they talked about their work.** It's optional, and it shows how they really
sound. In your own words:

> Do you have a mock interview, or a recording of an interview, where you talk about your projects? I'd love to use it.
> How you say things matters as much as what you did: it helps your resume and practice answers sound like you, and it
> saves you from telling me the same stories twice. A transcript works too. If you don't have one, we can do a short
> practice round now: you talk me through one or two projects out loud.

### When they share one

- **Text is what you need.** If you can listen to audio, do. If you can't, say so kindly and ask for the transcript: many
  recorders and meeting apps make one (Voice Memos, Zoom, Google Meet, Teams). If a transcription tool is already on their
  computer, offer to use it. Never upload a recording to a website, or install anything, without asking first. Ask
  for the raw transcript, not a cleaned-up one: the pauses, repeats and word choices are the point.
- **Be honest about what you can hear.** A transcript shows their words, phrasing and structure, not their tone or pace.
  Don't describe how their voice sounds unless you listened to it.
- **Other people are in it too.** With a real interview, ask them to share it only if they were allowed to record it. Work
  out which speaker is them (ask if it's unclear) and use only their words. Don't save the interviewer's name, their
  words or anything confidential. Leave the recording where it is; don't copy it into the job-search folder.
- **Facts go in the bank, once confirmed.** List the projects, numbers and roles they mentioned, and ask if each is
  right: people round up and misspeak when they talk. Then skip the questions it already answered.
- **Their voice goes in `profile/interview-notes.md`,** under "How I talk": words and phrases they really use, how they
  open and build a story, sentence length, and 3–5 short quotes of them at their best. Under "Habits to work on": hedging,
  long openings, "we" when they mean "I". Show it to them and ask, "does this sound like you?"

### The short practice round

If they have nothing to share and would like to try: ask them to dictate, then ask "Tell me about a project you're proud
of", and one natural follow-up. No scores. Use the answers the same way as a recording. If they'd rather not, go
straight on; never ask twice.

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

**Always ask what they drove.** It's half of a good resume line, and "we" hides it. For each project worth a line: "What
part of this was yours? What did you spot, push for, start or decide? What would have gone differently without you?" Save
it as **Drove** on the project, in words no stronger than theirs. If they supported someone else's work, save it as
support: that's honest, and it still counts. Ask once per project.

**Always ask about a headline,** whether or not their current resume has one. It's the one line under their name, and it's
optional. In your own words:

> Would you like a headline, the one line under your name? You don't need one: many readers go straight to your experience.
> It helps when there's something your experience doesn't explain by itself, like a change of field, being open to
> relocating, or a role that ended in a company restructuring.

- **No** (suggest this when nothing needs explaining): leave `headline` out of `base-resume.json`, even if their current
  resume has one, and write "No headline" in `profile/resume-rules.md`.
- **Yes:** ask what it should say, draft one short line from what they told you, and get their OK on the exact words. Save it
  as `headline` in `base-resume.json`, and the reason in `profile/resume-rules.md`.
- Never bring up a layoff, a restructuring or a gap in a headline unless they chose to.

## 3. Write the profile

Show each file's key points and ask "anything wrong or missing?" before moving on. Use the made-up examples in
`sample-profile/` (next to this file) for the shape of each one.

| File | From | What it holds |
|---|---|---|
| `profile/about-me.md` | Part 1 | Targets, level, years, where, work authorization, pay and contract, what they want next, draw, hard no's, positioning |
| `profile/experience-bank.md` | Parts 2–3 | One section per job, one subsection per project: role, what happened, what they drove, scale, outcome (exact numbers and where they come from), who saw it, tags, impact A/B/C. Then methods and tools, and a **Don't claim** list |
| `profile/base-resume.json` | Resume + Part 5 | `header` (name, phone, email, location, portfolio, linkedin: only what they want on a resume), `summary`, `experience` [{company, dates, title, location, bullets}], `skills` [{label, items}], `education` {degree, rest}, `font`, and `headline` only if they want one |
| `profile/resume-rules.md` | Part 5 | Start from the sample's rulebook, add their preferences. Banned phrases written as `- Never use "phrase" (why, date)` |
| `profile/interview-notes.md` | Part 4, and any recording or practice round | How I talk (with short quotes), favorite stories, habits to work on, weak spots to prepare |

Set `"name"` in `job-search.json` to their name.

`base-resume.json` notes: `dates` as written on their resume (`2022 - Present`); company, title, dates and location
are never changed by any later skill, so get them right now. Keep their current bullets: tailoring starts from them.

## 4. Adding facts later

"Add to my bank: …" → find the right job and project, add the fact with its number and source, and ask about anything
missing (role, scale, outcome). If it changes a "Don't claim" item, confirm first. Facts that come up elsewhere (an
edit in the tracker, an answer in a mock interview) are added the same way, only after the person confirms them.

**New roles come up.** The bank should grow with their search. When they want to apply for a kind of role the bank wasn't
built for (a new title, field or level, or a job link they bring), tell them what those jobs ask for that the bank is
missing or thin on, and ask 2–3 questions about it: have they done it, where, what did they drive, and what changed, with a
number if there is one? Encourage them, and say what it unlocks ("this would back up the top ask in 3 of your jobs"), but
never press or suggest facts. Check what they've already answered (a "no number, asked <date>" counts) and the **Don't
claim** list first, so nothing is asked twice. Don't hold up a resume or a run for the answers.

## 5. When it's done

Tell them every resume line will come only from the bank, that you'll ask about new things as jobs bring them up, and that
it keeps growing (say "add to my bank: …" any time, and
mock interviews add to it). During setup, say that's all you need from them, and go straight on to the tracker page and the
first batch (job-search-start step 5) without asking. Otherwise offer the next thing: a scan, or a job link or post they
already have.
