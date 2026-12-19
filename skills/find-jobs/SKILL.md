---
name: find-jobs
description: >
  Use when someone wants new job postings that match their search: "find me jobs", "any new postings?", "watch these
  companies", "check this job link", or "add LinkedIn to my search". Checks the career pages of companies on their
  watchlist, finds new companies with a web search, optionally searches LinkedIn, drops closed, stale and reposted
  jobs, and saves each match's full post for grading.
---

# Find jobs

Work in the person's job-search folder (it has `job-search.json`; see job-search-start). `scripts/` below means the
folder next to this file. Run the script from the job-search folder by its full path:
`python3 <this skill's folder>/scripts/find_jobs.py <command>` (on Windows, `py` instead of `python3`). It needs
Python 3.9+ and nothing else.

**Setup map.** While `job-search.json` has `"setup"` with `"finished": false`, this is **2. Scan** on the map. Show the map
when you start, with this step marked ▶ and "(you are here)"; job-search-start says how to draw it, and the step names
are in `setup.steps`. When it's done, add `"2. Scan"` to `setup.done`, move `setup.current` to the next step,
and show the map again.

**They left scanning out** (`parts.scan` is false in `job-search.json`)? Don't search on your own. Check and save the
links they send (`verify`, `post`), or take a pasted post straight to grade-job.

## Where jobs come from

Read [sources.md](sources.md) once before the first search; it explains each source and its limits.

| Source | What it is | On by default |
|---|---|---|
| **Company career pages** | Most companies post jobs through an applicant system (Greenhouse, Lever, Ashby, Workable, SmartRecruiters, Workday) with a public job feed. The script reads those feeds for every company on the watchlist: fast, exact post dates, no sign-in | yes |
| **Web search** | You search the web for postings on those applicant systems, which finds companies that aren't on the watchlist yet. The script then checks each link is still open and new | yes |
| **LinkedIn** | Signed-out public job pages, slowly. Opt-in only, after the person reads the warning in sources.md | no |

## 1. Settings (first time, or "change my search")

`search/search.json`. Start from `search-template.json` (next to this file) and fill it from `profile/about-me.md`,
or ask: target titles, levels to skip, cities, remote, how fresh.

**Keep the search wide.** They don't need to match every requirement to apply, so include close titles and neighboring
levels, and skip only what they said no to. Never drop a job at this stage over a missing skill, tool or years: grade-job
shows the gaps and they decide.

| Key | What it does |
|---|---|
| `title_include` | A title must contain one of these (lowercase substrings), e.g. `["research"]`, `["designer"]`, `["nurse"]` |
| `title_exclude` | Drop titles with any of these whole words (levels or roles they don't want) |
| `title_exclude_unless` | Drop a word unless a companion word is there, e.g. `{"quant": ["ux", "user"]}` |
| `titles` | The full target titles. Used for LinkedIn's search and for your web searches |
| `locations` | Each city as `{"label", "match": [substrings of location text], "radius_miles", "linkedin_query"}`; remote as `{"label", "remote": true, "countries": [...]}` |
| `posted_within_days` | Freshness. 3 for twice-a-day runs; 14–30 for a first look |
| `repost_window_days` | A job is "the same role" if the company posted that title within this many days (default 60) |
| `sources` | Turn `company_feeds`, `web_search` and `linkedin` on or off |
| `skip_companies` | Job boards that relist other companies' jobs, and companies they'd never join |
| `limits` | `max_new_per_run` (40), `max_tailor_per_run` (5), `seconds_between_requests` (1) |

**Always ask where to look, the sample included,** as its own question with the choices spelled out. They can pick
any mix:

> Where should I look for jobs? Pick any:
> 1. **Company career pages:** the companies on your watchlist, checked directly (recommended)
> 2. **Web search:** finds companies you haven't heard of, then checks each posting is still open (recommended)
> 3. **LinkedIn:** off unless you turn it on. Read the note in sources.md first: LinkedIn's terms don't allow
>    automated access, so it's your call and your risk.

Save the answer in `sources`. They can change it anytime ("change my job sources").

Show the search back in plain words ("Senior Product Designer roles in Austin within 50 miles or US remote, posted in
the last 3 days, skipping manager and director") and confirm.

## 2. The watchlist

`search/companies.json` lists companies and where their jobs live. Build it from the companies they name and the
companies in their draw (`about-me.md`); 15–40 is a good start.

```
find_jobs.py detect "Stripe" "Duolingo" "https://careers.example.com/jobs" --add
```
- A name: tries each system and keeps the board with the most open jobs. Show the sample titles it prints and ask if
  that's the right company: names collide ("Relativity" the software company vs. the rocket company).
- `NOT FOUND`: the company uses a system the script can't read (iCIMS, Taleo, its own site). Paste its careers page
  URL if they have it (`"Name=URL"`); otherwise web search and pasted links still cover it.
- Remove a company by deleting its entry, or pause it with `"paused": true`.

## 3. Run a search

```
find_jobs.py scan
```
Checks every watchlist company (and LinkedIn if it's on). Prints counts and the path of the run folder,
`search/runs/<stamp>/`, holding `candidates.json` and one `posts/<id>.md` per match. Already-seen postings, reposts,
closed and stale jobs and other titles are dropped; the counts say how many and why. A posting that doesn't say where
the job is gets kept, marked "location not listed". Use `--days 30` for a first look.

**Web search** (if `sources.web_search` is on): search for each main title on the applicant systems, newest first,
for example:
```
"UX Researcher" Chicago site:boards.greenhouse.io OR site:job-boards.greenhouse.io
"UX Researcher" remote site:jobs.lever.co OR site:jobs.ashbyhq.com
"UX Researcher" site:myworkdayjobs.com OR site:apply.workable.com OR site:jobs.smartrecruiters.com
```
Use your web search tool (restrict it to those sites if it can). Put every job link you find in a text file, one per
line, then:
```
find_jobs.py verify --file <links.txt> --run <stamp> --add-companies
```
`--run <stamp>` adds the matches to the same run. Most search results are old or closed; the script checks each one
and keeps only open, fresh, matching postings. "Couldn't check" means the site was busy or didn't answer: that is not
"closed". Keep those links and try them again next run. `--add-companies` puts the company behind each open posting on
the watchlist, even when that posting was too old or in the wrong place, so the next scan reads its career page directly.

**Workday links it couldn't check** are kept for the person to judge, listed under "Kept … Workday links" and in
`candidates.json` as `unchecked`. Workday often refuses to show a job to a script, usually because it was taken down
("probably closed"). Open each one with your own web tool if you have one: if the post is there, save it as a pasted
post and grade it; if the page says it's gone, drop it. List the rest with their links and let them decide. A match is
never dropped only because its address or post doesn't say where the job is.

**A link the person sends** ("is this one still open?"): `find_jobs.py verify <url>`, or `post <url>` to just save it.

If it says another scan is running, don't start a second one: say so and stop. When a site asks the script to slow
down, it leaves that site alone for the rest of the run and says how many postings it couldn't check; they come back
next run. Never work around a site's limits (another identity, faster retries, a different network).

## 4. After grading: record

Grade each candidate (grade-job), then write `search/runs/<stamp>/decisions.json`:
```json
[{"id": "gh-acme-123", "decision": "pick", "grade": "A"}, {"id": "lever-beta-9f2c", "decision": "skip", "grade": "D"}]
```
and run `find_jobs.py record <stamp>`. Recorded postings never come back in a later scan. For a Workday link you listed
for them to open, record `"decision": "shown"`, so they see it once. If the site was only busy, leave it out, and the
next run checks it again.

## 5. Report

The counts (scanned, new, dropped and why), then the candidates, newest first: title, company, location, posted, link.
Under them, the Workday links you couldn't check.
If they chose a tracker page and it isn't built yet (`parts.page` isn't false, `tracker.mode` is `"none"`), end with: "Next I
grade these. Your page opens as soon as the first one is graded, and that's where you'll review everything. Want me to
grade them?"
If there are none, say what was checked and suggest one change (more companies, a wider date window, another title).

## Commands

| Command | Does |
|---|---|
| `scan [--days N] [--all]` | Search the watchlist (and LinkedIn if on). `--all` includes already-seen postings |
| `verify URL… [--file f] [--run STAMP] [--add-companies]` | Check job links: open? new? matching? |
| `detect NAME\|URL\|"Name=URL"… [--add]` | Find a company's applicant system |
| `post URL [--out file]` | Save one job post as Markdown (exit 5: closed, 6: LinkedIn busy, 4: unsupported link) |
| `record STAMP` | Mark a graded run's postings as seen |
