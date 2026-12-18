# Job Search Skills

Skills that guide an AI coding agent (Claude Code, Codex, Cursor and others) through a job search: find new roles,
read what each one really screens on, tailor a one-page resume from your real experience, review and approve it in
your own tracker, keep applications current from your email, and practice interviews.

I built the first version for my own job search as a UX researcher. These skills are that setup rebuilt so anyone can use
it, for any role, with my details taken out. Use all of them, or only the parts you want: each skill works on its own. The write-up of why
and how is at [jusutaki.me/side-projects/job-search](https://jusutaki.me/side-projects/job-search/).

## Why skills for a job search

Job searching is a full-time job in itself. It runs end to end: finding roles, tailoring a resume, applying, following up, and preparing for interviews. Each phase lives somewhere different. My resume sat in a Google Doc where I made my edits, notes about my work were scattered across Claude chats, and openings were on LinkedIn or HiringCafe. Nothing tied them together, so it was hard to keep track of where everything stood.

Interview prep is the most crucial part and the hardest to practice. It takes repetition and honest feedback, and a second person to run mock interviews isn’t always available. I built this kit to keep the whole search in one place, from the first job post to the last interview, with a mock interviewer that’s ready whenever I am.

These skills do the mechanical parts and leave every decision to you:

- **Every resume line comes from your own facts.** An experience bank holds what you've actually done. A checker
  fails any resume with a number that isn't in it, a changed title or date, or a second page.
- **You see why.** Each job gets a plain summary and a table of what it screens on next to your evidence. Each
  resume line gets a red note saying which part of the post it answers and how strongly.
- **You decide and you apply.** You edit, approve or pass in your tracker. The agent never applies, never contacts
  anyone, and reads email read-only.
- **It learns your taste.** Make the same edit twice and it becomes a rule, so you never say it a third time.

**[job-search-start](skills/job-search-start/SKILL.md)** is the entry point. It sets up a job-search folder (or a
made-up sample to try first) and routes you to the right skill. During setup it shows a "you are here" map of the
steps ahead, with rough times, so you always know what's next:

```
Setup
  ✓ 1. Folder                    your job-search folder
  ✓ 2. Profile                   sample person: Alex Rivera (already filled in)
  ▶ 3. Tracker (you are here)    generate the page where you review, edit and approve jobs and resumes   ~5 min
  ○ 4. Find jobs                 choose your job sources, roles and places, then run a first search   ~10 min
  ○ 5. First picks               grade the matches, tailor a resume, post it to the tracker   ~10 min
  ○ 6. Review and ship           edit and approve in the tracker; the final PDF is built   ~5 min
  ○ 7. Schedule                  run the search twice a day (optional)   ~5 min

  Anytime
    Email sync      sync to your inbox to automatically update each application's status from the emails you receive
    Mock interview  practice for a specific job, with a scorecard
```

## Full kit or free chat: what you get

The full kit needs a **coding agent**: an AI that works in a folder on your computer and runs the kit's small Python
scripts. Claude Code is one (it needs a paid Claude plan or an API account); Codex, Cursor and Gemini CLI are others,
each with its own plans. A **chat app** (free Claude, ChatGPT or Gemini in a browser) can't open your folder or run
scripts, so it gets the thinking parts but not the automation.

| | Coding agent (full kit) | Free chat app |
|---|---|---|
| **Experience bank** | Saved in your folder and read every time | Text you keep and paste in, or keep in a project |
| **Find jobs** | Scans every company on your watchlist, searches the web, checks each link is still open and new, and remembers what you've seen | You find posts yourself and paste them in |
| **Grade a job** | Yes | Yes, for a post you paste |
| **Tailored resume** | Red note on every line, and a script fails any number, title or date that isn't in your bank | The text with notes; you check every number yourself |
| **Final PDF** | One page, built and checked | You copy the text into your own document |
| **Tracker** | A page to edit lines, approve and follow every application | None |
| **Learns your edits** | Same edit twice becomes a rule, applied from then on | Only if you keep the rulebook and paste it in |
| **Email updates** | Reads your inbox (read-only) and updates each application's stage | No |
| **Runs on its own** | Twice a day, or any schedule | No |
| **Mock interviews** | Yes | Yes, nearly the same |

**In short:** a free chat app is enough to grade a job, tailor a resume as text and practice interviews. Finding
jobs, the truth check, the PDF, the tracker and anything automatic need a coding agent. On a free plan, expect to hit
usage limits sooner: the skill's instructions and your bank fill much of each conversation.

To use a skill in a chat app, give it the skill's `SKILL.md` (for example
[grade-job](skills/grade-job/SKILL.md), [tailor-resume](skills/tailor-resume/SKILL.md) or
[mock-interview](skills/mock-interview/SKILL.md)) and your experience bank, then paste the job post.

## Installation

Claude Code, as a plugin:

```
/plugin marketplace add justinstmkim-stack/job-search-kit
/plugin install job-search@job-search-kit
```

Any agent, with [npx skills](https://github.com/vercel-labs/skills):

```bash
npx skills add https://github.com/justinstmkim-stack/job-search-kit
```

Install one skill only:

```bash
npx skills add https://github.com/justinstmkim-stack/job-search-kit --skill mock-interview
```

Check for updates:

```bash
npx skills check
npx skills update
```

Or copy the folders in `skills/` into your agent's skills folder.

**You'll need** Python 3.9 or newer (nothing else to install). To make PDFs: Pages or Word on a Mac, Word on Windows,
or LibreOffice anywhere. Optional: an email connector for your agent (for email tracking) and a web search tool
(for finding new companies).

Then tell your agent: **"Set up my job search."**

## Available skills

| Skill | What it does |
|-------|-------------|
| [job-search-start](skills/job-search-start/SKILL.md) | Entry point. Sets up your job-search folder (or the sample) and routes to the right skill |
| [build-experience-bank](skills/build-experience-bank/SKILL.md) | Intake interview that turns your resume and stories into the facts every resume line comes from |
| [find-jobs](skills/find-jobs/SKILL.md) | New postings from company career pages, a web search for new companies, and LinkedIn if you opt in |
| [grade-job](skills/grade-job/SKILL.md) | Pass/fail gates, a rough grade for sorting, a plain job summary, and what they screen on next to your evidence |
| [tailor-resume](skills/tailor-resume/SKILL.md) | A one-page resume for one job, built only from your bank, with a graded red note on every line, then checked |
| [build-tracker](skills/build-tracker/SKILL.md) | Your own tracker page to review picks, edit lines, approve, and follow every application |
| [review-and-ship](skills/review-and-ship/SKILL.md) | Acts on what you did in the tracker: final PDF from your edits, comments applied, edits learned |
| [track-applications](skills/track-applications/SKILL.md) | Keeps stages current from your email (read-only): confirmations, recruiter replies, interviews, rejections |
| [mock-interview](skills/mock-interview/SKILL.md) | Agreed questions, four asked with no feedback in between, then a scorecard with rewrites in your words |
| [run-job-search](skills/run-job-search/SKILL.md) | The whole loop now or on a schedule (twice a day works well) |

## How it fits together

```mermaid
flowchart LR
  bank[build-experience-bank] --> grade[grade-job]
  find[find-jobs] --> grade --> tailor[tailor-resume] --> tracker[(your tracker)]
  tracker -- approve, edit, comment --> ship[review-and-ship] --> you([you apply])
  email[track-applications] --> tracker
  tracker --> mock[mock-interview]
```

run-job-search puts these in order: tracker decisions first, then find, grade, tailor, post to the tracker, check
email, and a short report.

## Where jobs can be sourced from 

- **Company career pages.** Most companies post jobs through an applicant system (Greenhouse, Lever, Ashby, Workable,
  SmartRecruiters, Workday) that publishes a public job feed. You keep a watchlist of companies; each scan reads their
  feeds. Exact post dates, no sign-in, no key.
- **Web search.** Your agent searches the web for postings on those systems, which finds companies you haven't
  listed. Each link is checked against the company's feed, because search results are often weeks old.
- **LinkedIn, if you opt in.** Signed-out public job pages, slowly, one search at a time. LinkedIn's terms don't
  allow automated access, so it's off by default and the skill explains the risk before you turn it on.
- **Anything you paste.** A link or the text of any post.

Details: [find-jobs/sources.md](skills/find-jobs/sources.md).

## Your tracker

[build-tracker](skills/build-tracker/SKILL.md) starts from one skeleton page in two flavors:

- **A page on your own computer** (default, any agent): `python3 tracker/tracker.py serve` and open
  `http://127.0.0.1:8765`. Data stays as files in your job-search folder.
- **Your own Claude page**, if you use Claude's apps: a private page on claude.ai that also checks Gmail when you open
  it, and tells your open Claude session the moment you click Approve.

Either way you get the same page: picks with a job summary and the screened-on table, resume lines you click to
edit or comment, Approve / Send for revision / Pass, and every application with its stage, follow-up date and
history. It's a skeleton on purpose: ask your agent to change stages, columns or colors.

## Tips

- **Talk, don't type. It saves a lot of time.** Dictate your intake answers and mock interview answers (the microphone
  in your agent's app, or your computer's dictation: Fn twice on a Mac, Windows+H on Windows). It's faster, and you'll
  say far more out loud than you'd type. That detail is what makes resume lines and interview answers specific.
- **Spend the time on the bank.** A resume can only be as specific as your experience bank. An hour of intake
  saves you from rewriting every resume by hand.
- **Trust the table, not the grade.** The grade is a rough sort. What a job screens on next to your evidence is what
  tells you whether to apply.
- **Try the sample first.** Say "set up my job search" and choose the sample: a made-up person, a full run, about 20
  minutes. See [TESTING.md](TESTING.md).

## Privacy and safety

Your profile, jobs, resumes and tracker data live in your job-search folder (or your own Claude page). The skills
never put your details in URLs or send them anywhere else, never sign in to job sites for you, never apply or
contact anyone, and only read email. Job feeds are read politely, with a pause between requests.

## Write your own skills

These cover the parts of a job search that apply to most people. Your field may need more: a portfolio review, a
cover letter in your voice, a case-study prep. Copy a skill's folder, change its `SKILL.md`, and keep the job-search
folder layout ([job-search-start](skills/job-search-start/SKILL.md)) so the skills can share files.

## License

MIT
