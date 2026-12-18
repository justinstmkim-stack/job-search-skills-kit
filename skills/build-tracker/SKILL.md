---
name: build-tracker
description: >
  Use when someone wants a job application tracker: a page to review tailored resumes, edit lines, comment, approve
  or pass, and follow every application from applied to offer. Sets one up from the kit's skeleton, as a page on
  their own computer (any agent) or as their own Claude page, customizes it, and posts picks and updates to it.
---

# Build the tracker

Work in the person's job-search folder (see job-search-start). The skeleton is in `assets/` next to this file:
`index.html` (the page) and `tracker.py` (a small local server and command-line tool, standard library only). The
data shape is in [data-format.md](data-format.md).

**Setup map.** If `job-search.json` has `"setup"` with `"finished": false`, this is step 3 (Tracker) of the setup map: start by showing the map with this step marked ▶ and "(you are here)" (the map and how to draw it are in job-search-start; the step names are in `setup.steps`), and when it's done, add 3 to `done` and show the map again with the next step current.

## 1. Pick a kind

Ask which they want, and recommend the first unless they live in Claude's apps:

| | Local page (default) | Claude page |
|---|---|---|
| Works with | Any agent (Claude Code, Codex, Cursor…), any computer | Claude's apps, with artifact tools available |
| Lives at | `http://127.0.0.1:8765` while `tracker.py serve` runs | Their own private page on claude.ai, any device |
| Data | Files in `tracker/data/` | The page's database on claude.ai |
| Approve tells the agent | A note the agent reads (`tracker.py inbox`), or the next scheduled run | A message to their open Claude session |
| Email | The agent checks (track-applications) and the page shows the result | The page can also check Gmail itself when opened |

A third option for minimalists: no page. Picks are listed in chat and applications are kept in `applications.md`, a
Markdown table in the job-search folder. Tell them they lose click-to-edit and one-click approve.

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
python3 tracker/tracker.py merge applications/<id> '{"stage": "screen"}'
python3 tracker/tracker.py set scans/<stamp> <file.json>
python3 tracker/tracker.py inbox --clear                      what the page asked for (Approve, Send for revision)
python3 tracker/tracker.py inbox --wait 900 --clear           wait up to 15 minutes for the next click
```

## 2b. Claude page

Needs Claude's artifact tools (publish, declare capabilities, and the database tools). If they aren't available,
say so and offer the local page.
1. Publish `assets/index.html` as a **new** artifact: title "Job Application Tracker", icon "briefcase".
2. Declare its capabilities, exactly:
   ```json
   {"db": {}, "comments": {}, "assets": {}, "sample": {}, "user": {},
    "mcp": {"servers": [{"server": "Gmail", "tools": ["search_threads", "get_thread"]}]}}
   ```
   If that's refused because Gmail isn't connected, declare it without `mcp`; email can be added later.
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
  and again when tailor-resume's resume passes its check (the red-line resume replaces it). Local, `tracker.py card <job folder> --rank N`;
  Claude page, as in 2b. Rank = the order to review (best grade first, then fewest applicants, then newest).
- **A run** (run-job-search): `scans/<stamp>` with the counts and near misses.
- **An application**: create or merge `applications/<id>` (fields in data-format.md).

## 5. Show them around

Open it and walk through one pick: the job summary, the table of what they screen on with their evidence, the rough
grade (a sort, not a measurement), clicking a resume line to edit it, comments, then Approve, Send for revision, or
Pass. Then the applications list: stages, follow-up dates, and the "I applied" button.
