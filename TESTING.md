# Try it with a made-up person

This runs the whole kit for Alex Rivera, a made-up senior UX researcher in Chicago. Nothing about Alex is real.
About 20–30 minutes. Use a new, empty folder, for example `~/job-search-test`, and open your agent app there.

## 1. Set up (3 minutes)

Say **"Set up my job search"**.
- ✅ The first reply is a welcome: a diagram of the six steps, one line about the app you're in, and what steps 2 to 6 do.
  It asks which ones you want, and no question box opens yet. It asks nothing about your work.

Answer **"all"**.
- ✅ Now the settings, one question per step, each starting with the step's number: when to scan, what to see for each job,
  where to review, how stages stay up to date. Then who it's for.

Pick a schedule, the grade, a tracker page, by hand, and the test run.
- ✅ It introduces Alex: job, past work, what Alex is looking for and won't take.
- ✅ It creates `job-search.json` (your choices are under `parts`), `.gitignore`, `profile/` (five sample files) and
  `search/search.json` (UX research roles in Chicago and US remote, LinkedIn off).
- ✅ It shows a map with Intake ticked and "2. Scan (you are here)". Each later step shows the map again.

**Try a "no" too:** in another empty folder, answer "3 and 6".
- ✅ It only asks about the settings for step 3 and who it's for. Scan and Schedule read "off" on the map, and it doesn't
  bring up the steps you left out again.

## 2. Scan (5 minutes)

It asks where to look. Pick career pages and web search, then say **"Build my watchlist from these companies: Stripe,
Duolingo, Ramp, Kalshi, Figma, Chime, Coinbase"** and **"Find jobs posted in the last 30 days"**.
- ✅ `detect` reports each company's applicant system and a few sample titles; they're added to
  `search/companies.json`.
- ✅ The scan prints how many postings it checked and why it dropped the rest (other titles, other locations, too
  old, already seen), then the matches. Real postings change daily, so you may get none.
- ✅ If your agent can search the web, it also searches the applicant sites, checks each link, and reports how many
  were closed. Most are; that's expected. Workday links it couldn't check are listed for you to open.

No matches? It offers the made-up post in `skills/grade-job/sample-job-post.md` instead.

## 3. Grade and tailor (5 minutes)

Say **"Grade this job and tailor my resume"** with a match from step 2, or with the made-up post.
- ✅ A job folder in `jobs/` with `post.md` and `brief.json`: a plain summary, and a table of how well the job
  description matches Alex's experience (strong, partial, gap), 6 rows at most. The grade comes with a note that it's a rough sort.
- ✅ As soon as the first job is graded, it makes the kind of page you chose in setup, without asking again, and gives you
  the link. During the scan everything is still in the chat.
- ✅ A one-page `…_DRAFT.docx`, an `…_ANNOTATED.pdf` with a red note on every line, and `RESULT=PASS` from the check.

**Check the checker:** change a number in the job's `resume.json` (for example 18% → 19%) and say "run the resume
check". ✅ `FAIL: … the number 19 isn't in the experience bank`. Change it back.

## 4. Review (5 minutes)
- ✅ The job is there with its summary, table, grade and resume. A job that isn't tailored yet shows Alex's base resume,
  marked "Base resume", also with red notes.

Click a resume line and change a word, leave a comment on another line, then click **Approve**. If your agent doesn't
pick it up by itself, say **"Ship approved"** in the chat.
- ✅ Your comment is applied, your edit is kept, and `Resume_AlexRivera.pdf` (one page, no company name in the file
  name) is in the job folder. The job post opens in your browser. Nothing is sent to the company.
- ✅ The job reads **Submitted**, under Applications too, with a follow-up date in 7 days.
- ✅ Click **Not submitted yet**: it goes back to Ready to apply. Click **I submitted it**: it's Submitted again.
- ✅ Approve a job that still shows the base resume: the PDF is exactly what was on the page, word for word.
- ✅ Make the same kind of edit on a second job: it's added to `profile/resume-rules.md` as a rule.

## 5. Track (3 minutes)

Say **"The company wants a call on Tuesday"** about the job you just approved.
- ✅ It moves to Recruiter screen, with Tuesday as the follow-up date.

With an email connector, say **"Check my email for application updates"**.
- ✅ It only searches and reads. With the made-up person it only looks for jobs already in the tracker, so expect "no
  changes", plus a line on when it checked. None of your own applications should show up.

## 6. Mock interview (5 minutes)

Say **"Mock interview for the job I just submitted"**.
- ✅ It suggests dictating, proposes likely questions and waits for your OK, asks four with no feedback in between,
  then gives a scorecard with cuts, rewrites using only Alex's facts, and one habit to fix.
- ✅ Mention something that isn't in Alex's bank. It asks if it's right, then adds it to `profile/experience-bank.md`.
- ✅ Run a second one: it starts by saying what it's carrying over from the first.

## 7. Schedule (optional)

Say **"Run my job search twice a day"**.
- ✅ It shows exactly what it will add (a scheduled task in the Claude app, or your computer's scheduler with your
  agent's command line) and asks first. Then it does one run by hand and shows the report.
- ✅ The tracker page now names the scan times. Before this, it never mentions any.
- Remove it after testing: ask "stop the scheduled job search runs", or delete the task.

## Try it in a chat

In Claude, ChatGPT or Gemini, start a new chat, attach [chat-mode.md](skills/job-search-start/chat-mode.md) and a resume,
and say **"start"**.
- ✅ It shows the same six steps, says the three things that work differently in a chat, and asks if that's OK.
- ✅ After the intake it gives you `job-search-notes.md`. Attach that file and `chat-mode.md` in a new chat: it picks up
  where you left off.

## When you're done

- ✅ After the last step it says that's the whole kit, and asks if you want to set it up for yourself.

Say yes and Alex's files move to `test-run/`, then your own intake starts. Otherwise, delete the test folder.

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
