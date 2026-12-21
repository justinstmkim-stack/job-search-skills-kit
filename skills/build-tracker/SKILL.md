---
name: build-tracker
description: >
  Use when someone wants a job application tracker: a page to see each job's grade, edit the resume, comment, approve or
  pass, and follow every application from submitted to offer. Sets one up from the kit's skeleton, as their own Claude
  page or as a page on their own computer (any agent app), customizes it, and posts picks and updates to it.
---

# Build the tracker

Work in the person's job-search folder (see job-search-start). The skeleton is in `assets/` next to this file:
`index.html` (the page) and `tracker.py` (a small local server and command-line tool, standard library only). The
data shape is in [data-format.md](data-format.md).

**Setup map.** While `job-search.json` has `"setup"` with `"finished": false`, this is **Tracker page** on the map. Build
it right after the intake, without asking: they chose the kind in setup. Give them the link, and say the first batch is on
its way. Then add `"Tracker page"` to `setup.done`, set `setup.current` to `"First batch"`, and go straight on with
run-job-search's first batch.

## 1. Pick a kind

The page is optional. If they left it out (`parts.page` is false in `job-search.json`), don't offer it: picks are shown
in the chat, they approve by saying so, and applications are kept in `applications.md` (data-format.md). If they ask for
the page later, set `parts.page: true` and go on.

During setup, build it right after the intake: until the first batch arrives, the page says it's on its way. Otherwise
build it when there's a first pick to show, so it doesn't open empty. If they chose a kind in setup (`tracker.wanted` in
`job-search.json`), build that one and don't ask again, unless it can't work here. Otherwise recommend the **Claude page** if you're in one of
Claude's apps and have its artifact tools, and the **local page** anywhere else. Say which one and why, and let them
choose:

| | Claude page | Local page |
|---|---|---|
| Works with | Claude's apps, with artifact tools available | Any agent app, any computer |
| Lives at | Their own private page on claude.ai, any device | `http://127.0.0.1:8765` while `tracker.py serve` runs |
| Data | The page's database on claude.ai | Files in `tracker/data/` |
| Approve tells the agent | A message to their open Claude session | A note the agent reads (`tracker.py inbox`), or the next scheduled run |
| Email | The page can also check Gmail itself when opened | The agent checks (track-applications) and the page shows the result |

## 2a. Local page

1. Copy `assets/index.html` and `assets/tracker.py` into `<job-search>/tracker/`.
2. In `job-search.json`: `"tracker": {"mode": "local", "port": 8765}`.
3. Start it: `python3 tracker/tracker.py serve --open` (Windows: `py`). It opens the page; ask them to bookmark it.
   It only listens on this computer and refuses requests from other websites.
4. It runs while that terminal is open. If you can run background commands, start it for them when it's needed
   (check `http://127.0.0.1:8765/api/ping` first). If they want it always on, offer to set it to start at login
   (macOS: a LaunchAgent; Windows: Task Scheduler; Linux: a systemd user service) and show what you'd add first.

Commands the other skills use (run from the job-search folder):
```
python3 tracker/tracker.py card <job folder> --rank N         post a pick (keeps their edits and decisions)
python3 tracker/tracker.py list suggestions --where status=approved
python3 tracker/tracker.py get applications/<id>
python3 tracker/tracker.py ship <id> --pdf <file.pdf>         the final PDF is built: mark the job submitted
python3 tracker/tracker.py merge applications/<id> '{"stage": "screen"}'
python3 tracker/tracker.py set scans/<stamp> <file.json>
python3 tracker/tracker.py inbox --clear                      what the page asked for (Approve, Send for revision)
python3 tracker/tracker.py inbox --wait 900 --clear           wait up to 15 minutes for the next click
```

## 2b. Claude page

Needs Claude's artifact tools (publish, declare capabilities, and the database tools). If they aren't available,
say so and offer the local page.
1. Copy `assets/index.html` into `<job-search>/tracker/`, then publish that copy as a **new** artifact, never over one
   they already have: title "Job Application Tracker" ("Job Application Tracker (sample)" for the made-up person), icon
   "briefcase". (Publishing tools usually refuse files outside the person's own folder, and this skill's folder often is.
   It also leaves them a copy to customize.)
2. Declare its capabilities, exactly:
   ```json
   {"db": {}, "comments": {}, "assets": {}, "sample": {}, "user": {},
    "mcp": {"servers": [{"server": "Gmail", "tools": ["search_threads", "get_thread"]}]}}
   ```
   If that's refused because Gmail isn't connected, declare it without `mcp`; email can be added later.
   With Gmail declared, the page searches their inbox (read-only) each time they open it and adds applications it finds
   there. Say so. If they chose email in setup (`parts.email` is true), that's their yes; otherwise ask first. Leave `mcp` out if they left tracking out or want to update stages by hand (`parts.email` is false), and always
   for the made-up person (`setup.profile` is `"sample"`): it would put the tester's own applications in Alex's tracker.
3. In `job-search.json`: `"tracker": {"mode": "claude", "url": "<link>", "slug": "<slug>"}`.
4. Ask them to open the link signed in to claude.ai and pin it.

To write to it, use the artifact database tools with the slug: read an entry first, then merge-write only the fields
you change. To post a pick, `python3 <this skill's folder>/assets/tracker.py card <job folder> --print` prints the
entry; write its `data` to its `path`, keeping their fields (data-format.md) if the entry exists.

## 3. Make it theirs

The page is a skeleton; change it to fit how they work. The settings block at the top of the page's script:
```js
const CONFIG = { title: "Job Application Tracker", picks: true, followUpDays: 7 };
```
- `picks: false` for someone who only wants to track applications (no tailored resumes).
- The `STAGES` list right below it: rename labels freely; keep the keys.
- Anything else (columns, colors, a notes field, a new filter) is ordinary HTML and JavaScript: edit `index.html`.
  Keep the data shape and the `window.claude.use("db")` calls the same, so the other skills keep working. After an
  edit, reload the page and check that picks, Approve and the applications list still work.

## 4. Post to it (other skills call this)

- **A pick**, twice: when grade-job grades it S to B (the card shows their base resume so they can start editing),
  and again when tailor-resume's resume passes its check (the red-line resume replaces it). Local,
  `tracker.py card <job folder> --rank N`; Claude page, as in 2b. Rank = the order to review (best grade first, then
  fewest applicants, then newest).
- **A run** (run-job-search): `scans/<stamp>` with the counts and near misses.
- **An exported PDF** (review-and-ship): the pick becomes `shipped` and its application **Submitted**.
- **An application** they made on their own: create or merge `applications/<id>` (fields in data-format.md).
- **The schedule** (run-job-search): `meta/settings` with `{"schedule": "8:30 AM and 2:30 PM"}` once scans run on their
  own, and `""` when they stop. The page only mentions scan times when this is set.

## 5. Show them around

Open it and walk through one pick: the job summary, the table of how well the job description matches their experience, the rough
grade (a sort, not a measurement), clicking a resume line to edit it, comments, then Approve, Send for revision, or
Pass. Say what Approve does: you build the PDF from exactly what's on the page and mark the job as submitted, and
**Not submitted yet** undoes that if they haven't sent it. Then the applications list: stages and follow-up dates.
