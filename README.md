# Job Search Kit

I'm Justin S. Kim, a UX researcher. I built this for my own job search, and this is the same setup I use, with my
personal details taken out. There's a walkthrough demo at https://jusutaki.me/side-projects/job-search/

It runs in **Claude Code on a Mac** and does the busywork of a job search end to end:

1. **Scan.** Twice a day it searches LinkedIn for new roles that match you and drops reposts and job-board relists.
2. **Grade.** Every posting goes through pass/fail gates (role, level, location, hard requirements). The ones that pass
   get a short job summary, a table of what the job screens on next to your evidence, and a rough grade.
3. **Tailor.** For each pick it writes a one-page resume from your experience bank, grades every line against the post
   with a red note saying why, and checks every number against your bank.
4. **Review in your tracker.** A private page on claude.ai, only yours. Read the summary, click any resume line to edit
   it, leave comments, then Approve, Send for revision, or Pass.
5. **Ship.** Approve and Claude builds the final PDF, opens the job post for you to apply, and moves the job to your
   applications. It learns from your edits, so you don't make the same fix twice.
6. **Track.** With Gmail connected, stages move on their own from confirmations, recruiter emails, interview
   scheduling, rejections, and LinkedIn's application emails.
7. **Mock interview.** Pick an application: likely questions to approve, four questions with no feedback in between,
   then a scorecard with rewrites in your own words.

It never applies, never messages anyone, and never signs in to LinkedIn. You apply yourself.

## What you need
- A Mac (the resume builder and PDF export use macOS).
- The Claude desktop app with a paid plan, using its **Code** tab (Claude Code). The tracker page and the scheduled
  scans come from the app.
- Pages, free from the App Store (turns the resume into a PDF).
- Optional: Gmail connected in Claude (Settings → Connectors) for automatic stage tracking.

## Set up (about 10 minutes, plus 30–60 minutes of questions)
1. Download this repository (green **Code** button → **Download ZIP**) and unzip it somewhere like `Documents/`.
2. Open the Claude app → **Code** → choose the unzipped folder.
3. Say **"set me up"**. It checks your Mac, asks whether to try a made-up sample first, interviews you, writes your
   profile and LinkedIn search, creates your tracker page, and schedules the scans.

> **Tip: talk, don't type.** The interview goes much faster if you dictate your answers: use the microphone button in
> the Claude app, or Mac dictation (press Fn twice). Talk the way you'd tell a friend about a project: what happened,
> who was involved, what changed. Rambling is fine; Claude pulls out the facts and asks about anything that's missing.
> You'll say far more out loud than you'd type, and that detail is what makes your resume lines and interview answers
> specific. The same goes for mock interviews: say your answers out loud.

## Try it on the sample first
`examples/sample_profile/` is a made-up person (Alex Rivera, a UX researcher in Chicago). [TESTING.md](TESTING.md)
walks through the whole loop with it in about 30 minutes, with what each step should give you.

## Things you can say
| Say | What happens |
|---|---|
| "set me up" | First-run setup (or redo your profile) |
| "run the job scan" | A scan now (they also run on their own twice a day) |
| "add this job: <paste a post or a LinkedIn link>" | Grades and tailors one job you found, and puts it in your tracker |
| "ship approved" | Builds the PDF for everything you approved (it also happens the moment you click Approve) |
| "check my inbox" | Updates application stages from your email |
| "mock interview for <company>" | Prep questions, the mock, and a scorecard |
| "add to my bank: …" | Adds a fact your resumes can use |

## How LinkedIn works here
- **Finding jobs:** the scan reads LinkedIn's public job search and job pages, the ones anyone can see without signing
  in, slowly (a few seconds between requests, one search at a time, a cap per run). It never uses your account.
- **Tracking applications:** LinkedIn emails you when an application is sent, viewed, or closed, and when a recruiter
  messages you. With Gmail connected, the tracker reads those emails and moves the stage. Turn them on in LinkedIn:
  Settings → Notifications → Job seeking. When there's no email (Easy Apply often sends none), click "I applied
  myself" in the tracker.
- **Not included:** reading your signed-in LinkedIn "My jobs" page. That would need your LinkedIn login, which the kit
  never asks for.

## Before you start: three disclaimers
**The fit grade is rough.** The pass/fail gates do the real filtering. After that, each job gets a score out of 100
from five parts (domain 30, methods 20, level and scope 20, must-haves covered 20, how much the role draws you 10),
shown as a grade: S 85+, A 75–84, B 65–74, C 60–64. It's a fairly arbitrary rating, there to sort the list and make
fit easy to see at a glance, not to measure it; a few points either way mean nothing. What's worth reading is the job
summary and the table of what the job screens on next to your evidence.

**LinkedIn's rules.** LinkedIn's User Agreement doesn't allow automated access to its site. The scan only reads
public, signed-out pages, slowly and in small numbers, for your own search, but use it at your own risk. If you'd
rather not, turn the scheduled scans off and add jobs yourself with "add this job".

**Check what it writes.** Every line is built from facts you gave it and checked against your bank, but you're the one
sending the resume. Read it before you approve.

## Privacy
Your profile, scans and resumes stay in this folder on your Mac; `.gitignore` keeps `profile/`, `data/` and `jobs/`
out of git. Your tracker is a private page on your own claude.ai account. Gmail is read-only: the kit never sends,
replies, labels or deletes.

## What's in it
| Path | What it is |
|---|---|
| `CLAUDE.md` | How the agent works: the loop, the tracker's data, the rules it never breaks |
| `.claude/skills/` | setup, job-scan, read-jd, tailor-resume, sync-tracker, ship-resume, add-job, inbox-check, mock-interview |
| `intake/questions.md` | The intake questions setup asks |
| `config/search.json` | Your LinkedIn searches: titles, cities, radius, filters, limits |
| `scripts/` | LinkedIn search and job fetch (Perl), resume builder (macOS JavaScript), PDF export (Pages), resume check (Python) |
| `tracker/tracker.html` | Your tracker page; setup creates your own copy on claude.ai |
| `examples/` | The made-up sample profile, resume and job post |
