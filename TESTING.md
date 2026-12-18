# Try it with the made-up sample

This runs the whole loop for Alex Rivera, a made-up senior UX researcher in Chicago. Nothing in the sample is real.
About 20–30 minutes. Use a new, empty folder, for example `~/job-search-test`, and open your agent there.

## 1. Set up (3 minutes)

Say **"Set up my job search"** and choose the **sample**.
- ✅ It checks Python and creates `job-search.json`, `.gitignore`, `profile/` (five sample files) and
  `search/search.json` (UX research roles in Chicago and US remote, LinkedIn off).
- ✅ Its first reply shows the setup map: seven steps with rough times, plus email sync and mock interviews under
  "Anytime". After you pick the sample, steps 1 and 2 are ticked and Tracker reads "(you are here)". Each later step shows the map again.

## 2. Tracker (2 minutes)

Say **"Set up my tracker"** and choose the **local page**.
- ✅ `tracker/` has `index.html` and `tracker.py`; the page opens at `http://127.0.0.1:8765` and says there's nothing
  to review yet.
- If you use Claude's apps, try the Claude page instead: you get a private claude.ai link.

## 3. Find jobs (5 minutes)

Say **"Build my watchlist from these companies: Stripe, Duolingo, Ramp, Kalshi, Figma, Chime, Coinbase"**, then
**"Find jobs posted in the last 30 days"**.
- ✅ `detect` reports each company's applicant system and a few sample titles; they're added to
  `search/companies.json`.
- ✅ The scan prints how many postings it checked and why it dropped the rest (other titles, other locations, too
  old, already seen), then the matches. Real postings change daily, so you may get none.
- ✅ If your agent can search the web, it also searches the applicant sites, checks each link, and reports how many
  were closed. Most are; that's expected.

No matches? Paste the sample post in step 4 instead.

## 4. Grade and tailor (5 minutes)

Say **"Grade this job and tailor my resume"** with a match from step 3, or paste the made-up
`skills/grade-job/sample-job-post.md`.
- ✅ A job folder in `jobs/` with `post.md` and `brief.json`: a plain summary, and a table of what the job screens on
  next to Alex's evidence (strong, partial, gap). The grade comes with a note that it's a rough sort.
- ✅ A one-page `…_DRAFT.docx`, an `…_ANNOTATED.pdf` with a red note on every line, and `RESULT=PASS` from the check.
- ✅ Right after grading, a pick (B or better) appears in the tracker with Alex's base resume, marked "Base resume", a red note on every line,
  so you can edit lines before tailoring. The "what they screen on" table has 6 rows at most.
- ✅ After tailoring, the red-line resume replaces it and keeps any edits you made (reload the page).

**Check the checker:** change a number in the job's `resume.json` (for example 18% → 19%) and say "run the resume
check". ✅ `FAIL: … the number 19 isn't in the experience bank`. Change it back.

## 5. Review and ship (5 minutes)

In the tracker: click a resume line and change a word, leave a comment on another line, then click **Approve**.
Back in the chat, say **"Ship approved"**.
- ✅ Your comment is applied, your edit is kept, and `Resume_AlexRivera.pdf` (one page, no company name in the file
  name) is in the job folder. The job post opens in your browser. Nothing is submitted.
- ✅ The pick shows as Shipped, and the job appears under Applications as Ready to apply.
- ✅ Make the same kind of edit on a second pick: it's added to `profile/resume-rules.md` as a rule.

## 6. Email (optional, 3 minutes)

Only if your agent has an email connector. Say **"Check my email for application updates"**.
- ✅ It only searches and reads. For the sample, expect "no changes" (Alex isn't real), plus a line on when it
  checked, which the tracker shows.

## 7. Mock interview (5 minutes)

Say **"Mock interview for the job I just shipped"**.
- ✅ It suggests dictating, proposes likely questions and waits for your OK, asks four with no feedback in between,
  then gives a scorecard with cuts, rewrites using only Alex's facts, and one habit to fix.

## 8. Schedule (optional)

Say **"Run my job search twice a day"**.
- ✅ It shows exactly what it will add (a scheduled task in the Claude app, or your computer's scheduler with your
  agent's command line) and asks first. Then it does one run by hand and shows the report.
- Remove it after testing: ask "stop the scheduled job search runs", or delete the task.

## When you're done

Delete the test folder. To set up for real, make a new folder and say "Set up my job search" again.

## Testing the scripts without an agent

From the kit's folder (`python3`; on Windows `py`):
```bash
python3 skills/find-jobs/scripts/find_jobs.py --help
python3 skills/tailor-resume/scripts/build_resume.py --help
python3 skills/tailor-resume/scripts/make_pdf.py --help
python3 skills/build-tracker/assets/tracker.py --help
```

## If something goes wrong

| Problem | Fix |
|---|---|
| `NO_PDF_APP` | Install LibreOffice (free), or open the DRAFT .docx in Word, Pages or Google Docs and save it as PDF to the path it printed |
| macOS asks to let the terminal control Pages or Word | Click OK. It's how the PDF is made |
| The tracker page says it can't reach the tracker | Run `python3 tracker/tracker.py serve` in the job-search folder, then reload |
| Port 8765 is busy | `python3 tracker/tracker.py serve --port 8766` and set the same port in `job-search.json` |
| A company isn't found | It uses an applicant system the script can't read. Web search and pasted links still work |
| `PARTIAL` from LinkedIn | LinkedIn slowed the scan down. It keeps what it found; the next run catches up. Don't re-run right away |
