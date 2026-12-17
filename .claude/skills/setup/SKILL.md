---
name: setup
description: First-run setup for the Job Search Kit. Checks the Mac has what it needs, runs the intake interview (or loads the made-up sample profile), writes the profile and LinkedIn search settings, publishes the user's own tracker page, and schedules the twice-a-day scan. Use for "set me up", "start setup", "run intake", "try it with the sample", or when profile/experience_bank.md or config/tracker.json's url is missing.
---

# Setup

Work from the kit folder (the one with CLAUDE.md). Talk plainly; the user may not be technical. Do one part at a time
and say what's next. Setup can stop and resume: check what already exists before redoing a part.

## 0. Check the Mac
```bash
sw_vers -productVersion; which perl curl python3 osascript zip unzip
ls -d /Applications/Pages.app 2>/dev/null || mdfind "kMDItemCFBundleIdentifier == 'com.apple.iWork.Pages'" | head -1
```
- Not macOS → stop: the resume builder and PDF export need a Mac.
- No `python3` → macOS offers to install the Command Line Tools the first time it runs; ask the user to accept, then
  continue.
- No Pages → ask the user to install it from the App Store (free). Everything except the PDF export works meanwhile.
- The first PDF export asks for permission to control Pages: tell the user to click OK when macOS asks.

## 1. Sample or real?
Ask once: "Do you want to try it first with a made-up sample profile (about 10 minutes), or set it up for yourself
(about 30–60 minutes of questions)?"
- **Sample:** copy `examples/sample_profile/*` into `profile/`, keep `config/search.json` as shipped (a UX researcher
  in Chicago), and go to step 4. Tell the user the tracker, scans and resumes will be for "Alex Rivera", a made-up
  person, and that `profile/` gets replaced when they set up for real (step 2 again).
- **Real:** step 2.

## 2. Intake (real setup)
Before the first question, say this tip in one short paragraph:
> Talk, don't type: dictate your answers with the microphone button in the Claude app, or Mac dictation (press Fn
> twice). Ramble like you're telling a friend; I'll pull out the facts and ask about anything missing. You'll say far
> more out loud than you'd type, and that detail is what makes your resume lines and interview answers specific.

1. Ask for their current resume: a file path (PDF, Word, Pages) or pasted text. Read it.
2. Work through `intake/questions.md` part by part, **3–5 questions per message**, skipping anything the resume already
   answers. Ask follow-ups when an answer has no number, no scope, or no outcome. Never fill a gap with a guess.
3. Write the profile (show each file's key points and ask "anything wrong or missing?" before moving on):
   - `profile/about_me.md`: Part 1 (targets, level, years, where, work authorization, pay and contract, what they
     want next, draw, hard no's, positioning).
   - `profile/experience_bank.md`: Part 2–3, one section per job and project with role, what happened, scale,
     outcome (exact numbers, with the source), who saw it, tags, impact A/B/C, and a **Don't claim** list. Use the
     format of `examples/sample_profile/experience_bank.md`.
   - `profile/base_resume.json`: header (name, phone, email, location, portfolio, linkedin: only what they want on
     the resume), jobs (company, dates, title, location, current bullets), skills, education. Same shape as
     `examples/sample_profile/base_resume.json`.
   - `profile/resume_rules.md`: start from `examples/sample_profile/resume_rules.md` plus their Part 5 preferences.
   - `profile/interview_notes.md`: Part 4 (how they talk, favorite stories, weak spots).
4. Tell them they can add facts any time ("add to my bank: …") and that every resume line comes only from the bank.

## 3. LinkedIn search settings (real setup)
Write `config/search.json` from `about_me.md` (keep every setting the shipped file has; change only these):
- `keywords`: 1–3 lines, each a group of their target titles joined with OR in quotes, most important group first.
  Each line is one search per location, so fewer lines means a faster, gentler scan.
- `locations`: each city they'd work in (`workplace: "any"`, query as typed in LinkedIn's location box), plus
  `{"label": "Remote (US)", "query": "United States", "workplace": "remote"}` if they want remote.
- `radius_miles`, `posted_within_hours` (72 is a good default for twice-a-day scans).
- `title_must_match_any`: words every relevant title contains (e.g. "designer", "researcher").
  `title_exclude_any`: levels and roles they don't want (intern, junior, director, manager if IC only…).
Show the searches in plain words ("Senior Product Designer OR Product Designer II, in Austin within 50 miles and US
remote, posted in the last 3 days") and confirm.

## 4. Publish their tracker
The tracker is their own private page on claude.ai. Use the artifact tools (publish from a file, then declare
capabilities):
1. Publish `tracker/tracker.html` as a **new** artifact: title "Job Application Tracker", icon "briefcase".
2. Declare its capabilities, exactly:
   ```json
   {"db": {}, "comments": {}, "assets": {}, "sample": {}, "user": {},
    "mcp": {"servers": [{"server": "Gmail", "tools": ["search_threads", "get_thread"]}]}}
   ```
   If the declaration is refused because Gmail isn't connected, declare it without `mcp` and say email tracking can be
   turned on later (step 5).
3. Save the result to `config/tracker.json`: `{"url": "<claude.ai artifact url>", "slug": "<slug>"}`.
4. Ask them to open the link (signed in to claude.ai) and bookmark or pin it. It will say "Nothing to review yet"
   until the first scan.

If no artifact tool is available in this session, stop and say: "The tracker needs the Claude desktop app's Code tab
(or a Claude Code session with artifact tools). Open this folder there and say 'set me up' again."

## 5. Email tracking (optional, recommended)
The tracker moves each application's stage from email: company confirmations, recruiter replies, interview
scheduling, rejections, and LinkedIn's own application emails. It reads Gmail **read-only**.
- Connect Gmail in Claude: Settings → Connectors → Gmail. Then re-declare the tracker's capabilities with `mcp` if
  step 4 left it out. The first time the tracker checks email it asks the user to allow it.
- On LinkedIn: Settings → Notifications → Job seeking → turn on email for application updates (sent, viewed, and
  status changes), so LinkedIn applications show up too.
- Not on Gmail: everything else works; they'll move stages by hand in the tracker (one click).

## 6. Schedule the scans
Create two scheduled tasks in the Claude desktop app with the scheduled-task tool (or tell the user how: Claude app →
Code → Scheduled → New), both running in **this folder**:
- `job-scan-morning`, every day at 8:30 AM, and `job-scan-afternoon`, every day at 2:30 PM (offer to change times).
- Prompt for both: "Run `bash scripts/scan_guard.sh`. If it prints RUN, follow `.claude/skills/job-scan/SKILL.md`. If it
  prints SKIP, say so in one line and stop."
Explain: scans run while the Mac is awake and the Claude app is open; a missed scan runs once when it next can.

## 7. First scan
Offer to run the first scan now ("This takes 5–15 minutes"). If yes, follow `.claude/skills/job-scan/SKILL.md`.
Then show them the tracker and walk through one pick: the job summary, the table of what they screen on with their
evidence, the rough grade (a sort, not a measurement), and how to click a resume line to edit it, comment, or approve.

## What setup never does
Sign in to LinkedIn or any site for the user, enter passwords, apply to jobs, or send email.
