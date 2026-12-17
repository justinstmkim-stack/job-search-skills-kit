# Try it on the sample before your own search

This runs the whole loop with a made-up person, Alex Rivera, a senior UX researcher in Chicago
(`examples/sample_profile/`). Nothing in it is real. About 30 minutes.

## 1. Set up with the sample (5 minutes)
Open this folder in the Claude app's **Code** tab and say **"set me up"**, then choose **sample**.
- ✅ It checks your Mac and tells you if Pages is missing.
- ✅ It copies the sample profile into `profile/` and keeps the sample search (UX researcher roles in Chicago and US
  remote).
- ✅ It creates your tracker page and gives you its link. Open it: it says there's nothing to review yet.
- You can skip scheduling the scans for the test. If you schedule them, remove them afterwards (step 7).

## 2. Run a scan (5–15 minutes)
Say **"run the job scan"**.
- ✅ It reports how many postings it scanned, how many were dropped as not real (reposts, relists), and why jobs were
  skipped (each skip names the gate that failed).
- ✅ A ranked table of picks and near misses, fewer applicants first, each with a one-line why and its main gap.
- ✅ Each pick has a job folder in `jobs/` with a one-page DRAFT resume and an ANNOTATED copy with red notes.
- Real postings change every day, so your picks will differ. If nothing passes for Alex, say "add this job" and paste
  `examples/sample_job_post.md` (a made-up bank) to get one.

## 3. Review a pick in the tracker
Open (or refresh) the tracker.
- ✅ Each pick shows the **job summary** on top, then **what they screen on → your evidence → match**. Read that
  table first: it's the part to rely on. The grade under it is a rough sort.
- ✅ The red-line resume: every line has a grade and a red note quoting the post. Every number is one Alex gave.
- Click a line and change a word. Leave a comment on another line ("shorter"). Click **Send for revision**.
- ✅ In the Claude chat, it applies your comment, rebuilds the resume, and sends it back for review with a note on what
  changed. If the same kind of fix comes up twice, it becomes a rule in `profile/resume_rules.md`.

## 4. Approve and ship
Click **Approve**.
- ✅ Claude builds the final one-page PDF (`Resume_AlexRivera.pdf`, no company name), shows it in Finder, and opens
  the LinkedIn post. It never applies for you.
- ✅ The job moves to **Applications** as Ready. Click **I applied myself** and it moves to Applied.
- If the chat wasn't open when you clicked, say **"ship approved"**.

## 5. Mock interview
Say **"mock interview for <the company you approved>"**. Dictate your answers out loud.
- ✅ It proposes 6–10 likely questions for you to approve before it starts.
- ✅ Four questions, one at a time, with no feedback until the end.
- ✅ A scorecard out of 100: cuts quoting what you said, rewrites using only Alex's facts, and one habit to fix.

## 6. Email tracking (if Gmail is connected)
- ✅ The tracker's top line says when it last checked your email, and **Refresh** checks again. Alex's applications
  aren't real, so expect "No new job emails" unless you have real ones.

## 7. Clean up, then set up for real
- Delete the test tracker on claude.ai (open it → … → Delete) and any scheduled scans you created
  (Claude app → Code → Scheduled).
- Delete `data/` and `jobs/`, then say **"set me up"** and choose your own profile.

If a step doesn't do what's listed here, tell Claude what it got wrong; for resume habits, it writes a rule so it
doesn't happen again.
