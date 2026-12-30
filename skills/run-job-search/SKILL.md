---
name: run-job-search
description: >
  Use when someone says "run my job search", "any new jobs today?", "do the morning run", when a scheduled task
  starts a run, or when they want the job search to run by itself (twice a day, or on any schedule). Chains the
  installed job-search skills: act on tracker decisions, find new postings, grade them, tailor a resume for each pick,
  post picks to the tracker, check email, and report.
---

# Run the job search

Work in the person's job-search folder (see job-search-start). This skill only puts the other skills in order. Skip a
step whose part they turned off (`parts` in `job-search.json`), without mentioning it. Skip one whose skill isn't
installed or isn't set up, and say which in the report.

A run is often unattended: **don't ask questions mid-run.** Anything that needs the person goes in the report.

**Setup map.** While `job-search.json` has `"setup"` with `"finished": false`, this skill does two steps on the map:
**First batch** ("The first batch", below) and **Schedule** ("Put it on a schedule"). Show the map when each starts and
when each is done; job-search-start says how to draw it. Leave the map out of unattended runs.

## The first batch (setup)

Right after the tracker page, without asking. This is what they see first, so it should just work:

1. Say in one line: "Now I'll find jobs for you, grade them and tailor a resume for each pick. It takes about 15 minutes,
   and there's nothing for you to do. I'll tell you when they're on your page."
2. Write `batch: "running"` to `meta/settings` in the tracker, so the page says the first batch is on its way.
3. Do the run below (steps 2 to 7), with `scan --days 30` for a first look. Ask nothing: in the first batch, the person is
   watching but has no decisions to make. Between steps, one short line ("Checked 34 companies and found 6 new jobs.
   Grading them now.").
4. Set `batch` back to `""`. Add `"First batch"` to `setup.done` and set `setup.current` to `"Schedule"`.
5. Go straight on to the schedule (below). Set `setup.current` to `"4. Review"`. Then end the report with the page callout
   (build-tracker, "Tell them the page is there") and "Read each job, click a line to change it, then Approve or Pass."
   For their own Claude page, the last line is the offer to pin it.

## A run, step by step

0. **Guard** (scheduled runs): `python3 <this skill's folder>/scripts/run_guard.py <job-search folder>`. `SKIP` → say
   so in one line and stop. `RUN` → go on.
1. **Their decisions first** (review-and-ship): build the PDF for approved picks and mark them submitted, revise
   commented ones, record passes.
2. **Scan** (find-jobs): `scan`, then the web search and `verify --run <stamp>` if `web_search` is on. `PARTIAL`
   (LinkedIn slowed down) → carry on with what it found. "Another scan is running" → skip to step 6.
3. **Grade** (grade-job) every candidate, newest first: gates, rough grade, `brief.json` for the ones that pass. Write
   `decisions.json` (pick = S, A or B; skip = everything else; `shown` for a Workday link you only listed) and run
   `find_jobs.py record <stamp>`. Post each pick to the tracker right away (grade-job step 6): it shows with the base
   resume until it's tailored. With grading off, every candidate is a pick, newest first.
4. **Tailor** (tailor-resume) each pick in order (best grade, then fewest applicants if known, then newest), up to
   `limits.max_tailor_per_run`. Post each one that passes its check to the tracker (build-tracker); it replaces the
   base resume. Picks past the cap stay in the tracker with the base resume; say so. If a job's top ask isn't in the
   bank, or the bank is thin on it, make the resume anyway and put the question on its card (tailor-resume step 7).
5. **Log the run** in the tracker: `scans/<stamp>` with `run_at`, `label`, `scanned`, `new_real`, `picks`,
   `dropped_not_real`, and `near_misses` (C and D grades: grade, role, company, url, one-line note).
6. **Email** (track-applications), if an email tool is connected and `parts.email` isn't false.
7. **Report:**
   1. Picks and near misses in one table (grade, role and link, company, where, posted, applicants if known, one-line
      why, main gap), then one line of counts: scanned, dropped as not real, skipped by gate. Under it, any Workday
      links the site wouldn't show you, for them to open and judge.
   2. Where to review: the tracker link (`job-search.json`). "Read the summary and how well it matches your experience, click a line
      to edit or comment, then Approve, Send for revision, or Pass."
   3. Questions about experience the bank is missing or thin on, if any: which jobs, and what each asks. The resumes are ready either way.
      Group the same ask across jobs and lead with the one that helps most ("3 of today's 5 jobs want rapid research. Have
      you done any? It would strengthen all three."), at most 3, and none already answered.
   4. What step 1 did (submitted, with the PDF paths; revised; passed).
   5. Inbox changes and anything to act on (a reply owed, an interview coming up).
   6. If you have a push-notification tool and there are picks: "<K> new matches. Top: <role> at <company> (<grade>)."

In unattended runs, don't open pages or folders, and don't run mock interviews.

## Put it on a schedule

Optional. A schedule needs an app that can start work on its own on their computer (Claude Code, Codex and others). A
chat can't do that: there, they ask for a scan when they want one.

Twice a day works well (for example 8:30 AM and 2:30 PM), with `posted_within_days: 3` in `search.json` so a missed
run is caught up by the next one. If they chose times in setup (`schedule` in `job-search.json`), that's their yes: set it
up with those times without asking again, then say exactly what you made and how to stop it. Otherwise offer times, show
what you'll set up, and ask before creating anything. Skip it in a test run (`setup.profile` is `"sample"`) and mark
Schedule as skipped.

**The prompt every scheduled run uses** (with their folder's path):
> In `<job-search folder>`, use the run-job-search skill for one scheduled run.

**Claude desktop app:** a scheduled task in the Code tab (Code → Scheduled → New, or your scheduled-task tool),
working in the job-search folder, with the prompt above. It runs while the computer is awake and the app is open; a
missed run runs once when it next can.

**Any agent with a command-line mode,** run by the computer's own scheduler from the job-search folder:

| Agent | Command |
|---|---|
| Claude Code | `claude -p "<prompt>"` |
| Codex | `codex exec "<prompt>"` |
| Another agent | its own command for running one prompt and exiting (check its help first) |

| Computer | Scheduler |
|---|---|
| macOS | a LaunchAgent in `~/Library/LaunchAgents/` with `StartCalendarInterval` (runs a missed time when the Mac wakes) |
| Windows | Task Scheduler: `schtasks /create /tn "job-search-am" /sc daily /st 08:30 /tr "<command>"`, with "run as soon as possible after a missed start" turned on |
| Linux | a crontab line, e.g. `30 8,14 * * * cd <folder> && <command>` |

Unattended agents need permission for what a run does: run `python3` scripts, read and write files in the job-search
folder, use the network, search the web. Grant just those in the agent's own settings for that folder (for Claude
Code, an allow list in the folder's `.claude/settings.json`, such as `"Bash(python3:*)"`, `"WebSearch"`, `"Read"`,
`"Edit"`, `"Write"`). Don't turn permission checks off entirely.

Then do one run by hand with the same command, so they see a report before trusting the schedule (not needed right
after the first batch).

Once it's on, add `"Schedule"` to `setup.done` if setup isn't finished, and save the times in their own words: `parts.schedule: true` in `job-search.json`, and `meta/settings` in the
tracker so the page can name them (local: `python3 tracker/tracker.py merge meta/settings '{"schedule": "8:30 AM and
2:30 PM"}'`; Claude page: the same field). Change it when the times change.

**To stop:** delete the scheduled task, the LaunchAgent, the Windows task or the crontab line, then set
`parts.schedule: false` and `"schedule": ""`.
