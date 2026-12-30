# Try it with a made-up person

This runs the whole kit for Alex Rivera, a made-up senior UX researcher in Chicago. Nothing about Alex is real.
About 20–30 minutes. Use a new, empty folder, for example `~/job-search-test`, and open your agent app there.

## 1. Set up (3 minutes)

Say **"Start my job search"**.
- ✅ The first reply is a welcome: a diagram of the six steps with your experience bank in the middle, a tip to put in as
  much of your experience as you can and why, one line about the app you're in, and what steps 2 to 6 do.
  It says that after your intake, the agent takes it from there. It asks which steps you want, and no question box opens
  yet. It asks nothing about your work.
- ✅ In the Claude desktop app, the chat is named "My job search" (then "Job search test run" once you pick the test run),
  not "Job search setup".

Answer **"all"**.
- ✅ Now the settings, one question per step, each starting with the step's number: when new batches come in, what to see
  for each job, where to review, how stages stay up to date. Then test run or for you.

Pick twice a day, the grade, the Claude page, by hand, and the test run.
- ✅ It says your choices back, and that it looks on company career pages and with a web search, LinkedIn off.
- ✅ It introduces Alex: job, past work, what Alex is looking for and won't take.
- ✅ It creates `job-search.json` (your choices are under `parts`, the times under `schedule`), `.gitignore`, `profile/`
  (five sample files) and `search/search.json` (UX research roles in Chicago and US remote, LinkedIn off).
- ✅ It shows the map: Your choices and Intake ticked, and Tracker page, First batch and Schedule marked "agent".

**Try a "no" too:** in another empty folder, answer "3 and 6".
- ✅ It only asks about the settings for step 3 and test run or for you. Scan and Schedule read "off" on the map, and it
  doesn't bring up the steps you left out again.

## 2. Your page and the first batch (about 15 minutes, nothing for you to do)

- ✅ Without asking, it makes your tracker page and shows it in its own callout with the link, not buried in a paragraph. Open it: it says your first batch is on its way.
- ✅ It says it's starting the first batch and that there's nothing for you to do. Then it scans, grades and tailors with no
  questions, with one short line between steps.
- ✅ The scan reports how many postings it checked and why it dropped the rest (other titles, other places, too old,
  already seen). If your agent can search the web, it also checks each link it found. Workday links it couldn't check are
  listed for you to open.
- ✅ Each pick has a folder in `jobs/` with `post.md` and `brief.json` (a plain summary, and a table of how well the job
  description matches Alex's experience, 6 rows at most), a one-page `…_DRAFT.docx`, and an `…_ANNOTATED.pdf` with a red
  note on every line. The grade comes with a note that it's a rough sort.
- ✅ The resume lines lead with what changed (the 18%, the 11%) and what Alex pushed for or started, not duties. Each
  bullet's red note ends with the project in Alex's bank it came from.
- ✅ The schedule: in a test run it says what it would set up and marks it skipped.
- ✅ It ends with the map and the callout again: your first batch is on your page. The picks are there when you reload.
  In a test run it doesn't offer to pin the page. In a real setup with a Claude page, the last thing it asks is whether to pin
  it for you; say yes, and it's in your claude.ai sidebar.

Nothing found? It widens the search to 30 days, then uses the made-up post in `skills/grade-job/sample-job-post.md`.

**In your own setup:** describe a project without a number.
- ✅ It asks for one, with examples. Say you don't have one: it saves what changed and moves on.
- ✅ Tell a story with "we" all the way through. It asks which part was yours: what you spotted, pushed for or decided.
- ✅ It asks if you'd like a headline and says it's optional. Say no: none of your resumes has one.
- ✅ A job whose top ask isn't in your bank, or is there without a result, still gets its resume, with a question on the page. Answer in the comment box
  and send it for revision: the answer goes in your bank and into the resume.
- ✅ When several jobs in a batch want the same missing thing, it asks once and says how many jobs it would help.

**Check the checker:** change a number in the job's `resume.json` (for example 18% → 19%) and say "run the resume
check". ✅ `FAIL: … the number 19 isn't in the experience bank`. Change it back. Then change the project at the end of a
red note to a made-up one, "(from: Checkout redesign)". ✅ `FAIL: … isn't a project in the experience bank`.

**Ask about the ATS:** "Will this resume pass the ATS?" ✅ Two or three sentences: a person makes the call, what can rule you
out are the questions on the application, and a link to what recruiters say. No score, and no list of keywords to add.

## 3. Review (5 minutes)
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

## 4. Track (3 minutes)

Say **"The company wants a call on Tuesday"** about the job you just approved.
- ✅ It moves to Recruiter screen, with Tuesday as the follow-up date.

With an email connector, say **"Check my email for application updates"**.
- ✅ It only searches and reads. With the made-up person it only looks for jobs already in the tracker, so expect "no
  changes", plus a line on when it checked. None of your own applications should show up.

## 5. Mock interview (5 minutes)

Say **"Mock interview for the job I just submitted"**.
- ✅ It suggests dictating, proposes likely questions and waits for your OK, asks four with no feedback in between,
  then gives a scorecard with cuts, rewrites using only Alex's facts, and one habit to fix.
- ✅ Mention something that isn't in Alex's bank. It asks if it's right, then adds it to `profile/experience-bank.md`.
- ✅ Run a second one: it starts by saying what it's carrying over from the first.

## 6. Schedule (for your own setup)

In a real setup with a schedule, right after the first batch:
- ✅ It sets up the times you chose without asking again, and says exactly what it made (a scheduled task in the Claude
  app, or your computer's scheduler) and how to stop it.

In the test run, say **"Run my job search twice a day"** to try it: it shows what it will add and asks first.
- ✅ The tracker page now names the scan times. Before this, it never mentions any.
- Remove it after testing: ask "stop the scheduled job search runs", or delete the task.

## Try it in a chat

In Claude, ChatGPT or Gemini, start a new chat, attach [chat-mode.md](skills/job-search-start/chat-mode.md) and a resume,
and say **"start"**.
- ✅ It shows the same six steps, says the three things that work differently in a chat, and asks if that's OK.
- ✅ After the intake it goes straight into a first batch of up to 3 jobs, without asking, then shows them for review.
- ✅ It gives you `job-search-notes.md`. Attach that file and `chat-mode.md` in a new chat: it picks up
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
