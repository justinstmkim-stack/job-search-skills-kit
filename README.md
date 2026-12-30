# Job Search Skills Kit

Skills that guide an AI assistant through your whole job search. You talk through your work once. From there it finds
jobs, grades how well each one fits you, drafts a one-page resume for it, keeps track of your applications and runs mock
interviews. You review everything, and you do the applying.

I built the first version for my own job search as a UX researcher. These skills are that setup rebuilt so anyone can use
it, for any role, with my details taken out. The write-up of why and how is at
[jusutaki.me/side-projects/job-search](https://jusutaki.me/side-projects/job-search/).

## How it works

1. **Intake.** You share your resume and talk through your work. That becomes your **experience bank**, the only place your
   resume lines come from.
2. **Scan (optional).** It searches the web for new jobs that match, when you ask or on a schedule. Already have jobs in
   mind? Skip this and bring your own job links or descriptions.
3. **Grade and tailor.** It grades how well each job fits you and drafts a one-page resume that leads with your impact.
4. **Review.** You check the grade, edit the resume and approve it. Approving builds the PDF and marks the job as
   submitted. You send it in yourself.
5. **Track.** You see every application's stage, kept current from your email or by hand.
6. **Mock interview.** You practice with the job's post and your own stories. New things you say go back into your
   experience bank.

```
1. Intake: you add your resume, experiences and stories, once
   │
   ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                             YOUR EXPERIENCE BANK                             │
└──────────────────────────────────────────────────────────────────────────────┘
                 │             ▲                                      ▲
                 ▼             │                                      │
2. Scans   ─▶ 3. LLM grades   ─▶ 4. You review ─▶ 5. Track your  ─▶ 6. Mock
   jobs          JD match and      the output,       applications      interview
   online        tailors resume    approve,          (better if you
                                   or edit           connect email)
```

> **Tip: put in as much of your experience as you can!** Every resume is built by matching your experience bank to the job
> description, so the agent can only use what's in there. Projects, results, numbers, things you pushed for: it can be
> messy, and small projects count too. When a new job wants something your bank doesn't say enough about, the agent asks
> you, and your answer helps every later resume that needs the same thing.

You do the intake once. After that it's a circle: steps 2 to 6 run side by side, so you can practice for one interview
while the next scan looks for more jobs. Each round makes the next one better. A mock interview brings out a story you
forgot to mention, it goes into your bank, and your next resume and your next interview can both use it.

**Pick the parts you want.** Intake and the tailored resume are the core. Scanning, the schedule, grading, the tracker
page, tracking and mock interviews are optional, and you can turn any of them on later.

## Why I built this

Job searching is a full-time job in itself. It runs end to end: finding roles, tailoring a resume, applying, following
up, and preparing for interviews. But for some reason, it's a segmented experience: each phase of the job search lives
somewhere different, with no unified platform. For example, my resume sat in a Google Doc where I made my edits, notes
about my work were scattered across Claude chats, and openings were on LinkedIn, HiringCafe, or Google searches I ran
for direct Greenhouse and Ashby links. Nothing tied them together, so none of these platforms remembered the things I
shared from one to the next.

And when you need to apply as soon as possible for the chance to actually be reviewed by a recruiter, that friction can
compound into losing out on potential matches. When Enhancv, a resume builder, [interviewed 25
recruiters](https://enhancv.com/blog/does-ats-reject-resumes/), about half said applying early helps, because they review
applications in the order they arrive. One Microsoft recruiter [told
Huntr](https://huntr.co/blog/what-recruiters-actually-do-with-your-resume) that once five good candidates are
interviewing, they stop looking.

> **Quick thought on resumes:** the kit focuses on highlighting the impact of your work: the numbers, and what you really
> drove. "Passing" the ATS (the software companies use to collect applications) isn't something it worries about, because
> most of that is a myth. [Recruiters say a person makes the call](https://www.ere.net/articles/whos-rejecting), and the
> claim that software rejects 75% of resumes [traces back to a company that sold resume
> help](https://www.askamanager.org/2020/10/your-job-application-was-rejected-by-a-human-not-a-computer.html). What can rule
> you out automatically are the questions on the application, like work authorization. [More on what recruiters
> say](skills/tailor-resume/what-recruiters-say.md).
>
> It also doesn't make things up. Every line is pulled from the experience bank you build together, and if it doesn't have
> enough on something a job asks for, it asks you a follow-up.
>
> I also don't believe in automating resumes for auto-apply. The applicant still needs to be the judge of quality, and we
> must stay in the loop. So the kit drafts, you edit and approve, and you're the one who applies.
>
> **Quick thought on interview prep:** it's arguably the most crucial part and the hardest to practice. It takes
> repetition and honest feedback, and a second person to run mock interviews isn't always available. But I haven't found
> a good interview prep platform that gets better through iteration.

So I built this kit to bring all the information together in one place, from the first job post to the last interview,
with a mock interviewer that's ready whenever I am and remembers what I worked on last time.

These skills do the mechanical parts and leave every decision to you:

- **Every resume line comes from your own facts,** and says which project it came from. A checker fails any resume with a
  number or a project that isn't in your experience bank, a changed title or date, or a second page.
- **You don't need to match everything.** The scan and the grade are generous on purpose, because you don't have to meet
  every requirement to apply. A missing tool or skill shows up as a gap, and you decide. Only real blockers rule a job out,
  such as a license you don't have or something on your own "no" list.
- **No keyword stuffing, and no "ATS score".** A term from the job post goes in your resume only when your experience backs
  it up, in a line about what you did.
- **You don't wait on questions.** When your bank is missing something a job wants, or only covers it a little, you get the
  resume first. Then it asks if you have something to add.
- **You see why.** Each job gets a plain summary and a table of how well the job description matches your experience. Each
  resume line gets a red note saying which part of the post it answers and how strongly.
- **You decide and you apply.** You edit, approve or pass in your tracker. The agent never applies, never contacts
  anyone, and reads email read-only.
- **It learns your taste.** Make the same edit twice and it becomes a rule, so you never say it a third time.

## Try it before you put your own information in

You can do a test run first. You go through the steps as **Alex Rivera**, a made-up senior UX researcher in Chicago whose
resume, work stories and preferences are already filled in. Nothing about you is needed, and it takes about 20 minutes.

You see Alex get a real job graded, a resume tailored for it, and a practice interview. Then you decide if the kit is worth
your time. If it is, you start your own intake, and Alex's files are kept apart from yours.

Follow the steps below, and pick **Try a test run first** when setup asks.

## Get started

Two ways in, depending on the AI you have. Not sure which? See [Which AI to use](#which-ai-to-use).

### In an app that works on your computer (Claude Code, Codex and others)

1. **Make a folder** for your job search, for example `job-search` in your Documents. Everything the kit makes is saved
   there.
2. **Download the kit:** [get the ZIP](https://github.com/justinstmkim-stack/job-search-skills-kit/archive/refs/heads/main.zip),
   or click the green **Code** button at the top of this page, then **Download ZIP**. Unzip it and move the
   `job-search-skills-kit-main` folder into your job search folder.
3. **Open your job search folder in your app.** In the Claude app: the Code tab, a new session, then pick the folder.
4. **Add the skills.** Paste this into the chat:

   > Copy every folder in `job-search-skills-kit-main/skills` into this project's skills folder (`.claude/skills` for Claude
   > Code, `.agents/skills` for Codex and most others).

5. **Start a new session** in the same folder, so it loads the skills, and say **"Start my job search."**

You'll need Python 3.9 or newer, and something that makes PDFs (Pages or Word on a Mac, Word on Windows, or LibreOffice
anywhere). Setup checks for Python. An email connector and a web search tool are optional.

<details>
<summary>Prefer the command line?</summary>

These replace steps 2 and 4. In Claude Code in a terminal, add the kit as a plugin:

```
/plugin marketplace add justinstmkim-stack/job-search-skills-kit
/plugin install job-search@job-search-skills-kit
```

In any other agent app, run [npx skills](https://github.com/vercel-labs/skills) from your job search folder (it needs
Node.js):

```bash
npx skills add https://github.com/justinstmkim-stack/job-search-skills-kit
```

</details>

### In a chat (Claude, ChatGPT or Gemini, free or paid)

1. **Download one file:** open [chat-mode.md](skills/job-search-start/chat-mode.md) and click the download button at the
   top right of the file. It's the whole kit.
2. **Start a new chat** and attach that file and your resume.
3. Say **"start"**.

### What happens next

1. It welcomes you with a diagram of the six steps and what each one does, and tells you if anything works differently in
   the app you're using.
2. You pick the steps you want, then go through the settings for those: when new jobs come in, where to review, email or
   by hand.
3. You choose to start your own job search (recommended, 30 to 60 minutes of talking), or try a
   [test run](#try-it-before-you-put-your-own-information-in) as a made-up person first (about 20 minutes).
4. You do the intake. **That's the only setup step that needs you.** After it, the agent makes your tracker page, finds
   jobs, grades them, tailors a resume for each and posts them to your page, without stopping to ask. Then it turns on
   your schedule, and you review the batch.

In an agent app, a map shows where you are and who does each step:

```
Your setup
  ✓ Your choices               you     the steps you want, and when new jobs come in
  ▶ 1. Intake (you are here)   you     your resume and stories become your experience bank   30–60 min
  ○ Tracker page               agent   made as soon as your intake is done
  ○ First batch                agent   2. Scan, 3. Grade and tailor: finds jobs, grades them, tailors a resume
                                       for each pick and posts them to your page. Nothing for you to approve   ~15 min
  ○ Schedule                   agent   a new batch at 8:30 AM and 2:30 PM, starting after the first one
  ○ 4. Review                  you     approve or pass on each job on your page

Anytime
    5. Track                   you     every application's stage, kept current from your email
    6. Mock interview          you     practice for a specific job, with a scorecard
```

## Which AI to use

All six steps work in a chat and in an agent app. The difference is how much happens by itself.

| | Agent app<br>Claude Code, Codex | Chat<br>Claude, ChatGPT, Gemini |
|---|---|---|
| **1. Intake** | Saved in a folder on your computer | Saved in one notes file you attach next time |
| **2. Scan** | Reads company career pages and searches the web, when you ask **or on a schedule** | Searches the web when you ask, or paste a post |
| **3. Grade and tailor** | Same grade and resume. A script checks every number against your bank | Same grade and resume. Check the numbers yourself |
| **4. Review** | **A tracker page**, made right after your intake, where you edit, comment and approve | In the chat: ask for changes, or share your own PDF |
| **5. Track** | On the page, from your email or by hand | A table in your notes file. Tell it what's new |
| **6. Mock interview** | Yes | Yes |

Setup checks which one you're in, tells you what's different, and asks if that's OK before it starts. Prices, free
plans, settings worth turning on and which model to pick for each step:
**[docs/choosing-an-ai.md](docs/choosing-an-ai.md)**.

## The skills

You never have to call these by name. Say what you want ("find new jobs", "mock interview for Acme") and the right one
starts. Each also works on its own.

| Step | Skill | What it does | Do you need it? |
|---|---|---|---|
| Start | [job-search-start](skills/job-search-start/SKILL.md) | Shows how it works, asks which parts you want, sets up your folder | Yes |
| 1. Intake | [build-experience-bank](skills/build-experience-bank/SKILL.md) | Interviews you and turns your resume and stories into the facts every resume line comes from | Yes |
| 2. Scan | [find-jobs](skills/find-jobs/SKILL.md) | Finds new postings on company career pages and the web, and on LinkedIn if you turn it on | Optional. You can bring your own job links or descriptions |
| 3. Grade and tailor | [grade-job](skills/grade-job/SKILL.md) | Reads the post, grades the fit, and shows how well the job description matches your experience | Yes. Tailoring is built on it, but you can turn the grade off |
| 3. Grade and tailor | [tailor-resume](skills/tailor-resume/SKILL.md) | Writes a one-page resume from your bank that leads with your impact, with a red note on every line saying what it answers and which project it comes from | Yes |
| 4. Review | [build-tracker](skills/build-tracker/SKILL.md) | Makes the page where you read grades, edit resumes, approve and follow applications | Optional |
| 4. Review | [review-and-ship](skills/review-and-ship/SKILL.md) | Builds the final PDF from what you approved, marks the job as submitted, and learns from your edits | Yes |
| 5. Track | [track-applications](skills/track-applications/SKILL.md) | Keeps each application's stage current, from what you say or from your email (read-only) | Optional |
| 6. Mock interview | [mock-interview](skills/mock-interview/SKILL.md) | Asks four questions, then gives a scorecard and rewrites in your words. Adds what it learns to your bank | Optional |
| Steps 2 to 5 | [run-job-search](skills/run-job-search/SKILL.md) | Does a whole round in one go, now or on a schedule | Optional |

To install one skill only:

```bash
npx skills add https://github.com/justinstmkim-stack/job-search-skills-kit --skill mock-interview
```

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

Optional, and only in an agent app. [build-tracker](skills/build-tracker/SKILL.md) makes it one of two ways:

- **Your own Claude page,** if you use Claude's apps: a private page on claude.ai that opens on any device. It can check
  Gmail when you open it, and it tells your open Claude session the moment you click Approve.
- **A page on your own computer,** with any agent app: run `python3 tracker/tracker.py serve` and open
  `http://127.0.0.1:8765`. Your data stays as files in your job-search folder.

Either way you get the same page: each job with a short summary, its grade and what it screens on; a resume you can click
to edit or comment on; Approve, Send for revision and Pass; and every application with its stage, follow-up date and
history. Approving builds the PDF from exactly what's on the page and marks the job as submitted. If you haven't sent it
yet, one click puts it back. Ask your agent to change the stages, columns or colors.

## Tips

- **Talk, don't type. It saves a lot of time.** Dictate your intake answers and mock interview answers (the microphone
  in your AI's app, or your computer's dictation: Fn twice on a Mac, Windows+H on Windows). It's faster, and you'll
  say far more out loud than you'd type. That detail is what makes resume lines and interview answers specific.
- **Share how you talk.** If you have a mock interview, or an interview you were allowed to record, bring it (or its
  transcript) to the intake. It helps your resume and practice answers sound like you. No recording? Do a short practice
  round instead.
- **Trust the table, not the grade.** The grade is a rough sort. How the job description matches your experience, point by point, is what
  tells you whether to apply.
- **Not sure yet? Try the test run.** Say "start my job search" and pick the test run: every step as a made-up person, about 20
  minutes. See
  [TESTING.md](TESTING.md).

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
