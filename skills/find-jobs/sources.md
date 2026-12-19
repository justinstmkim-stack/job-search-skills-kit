# Job sources: what each one is good for

## Company career pages (the watchlist)

Most companies don't host their own job pages. They use an applicant system, and those systems publish every open
job as a public feed, the same one the company's careers page is built from. The script reads:

| System | Careers links look like |
|---|---|
| Greenhouse | `boards.greenhouse.io/<company>`, `job-boards.greenhouse.io/<company>` |
| Lever | `jobs.lever.co/<company>` |
| Ashby | `jobs.ashbyhq.com/<company>` |
| Workable | `apply.workable.com/<company>` |
| SmartRecruiters | `jobs.smartrecruiters.com/<company>` |
| Workday | `<company>.wd1.myworkdayjobs.com/<site>` (wd1 to wd5 and others) |

Good: exact post dates, the full description, no sign-in, no key, light on the company's servers (one request per
company per scan, a pause between requests, and a site that asks it to slow down is left alone until the next run).
It's the source the kit trusts most. Workday is the fussiest: its sites slow a script down quickly and won't show it
some jobs, so a Workday link that can't be checked is kept for you to open, not thrown away.

Limits: it only sees companies on the watchlist, and some companies use systems it can't read (iCIMS, Taleo,
SuccessFactors, their own sites). Web search and pasted links cover those.

## Web search (finding new companies)

Your agent's own web search, pointed at the applicant systems above, finds postings at companies nobody put on the
watchlist. The script then checks every link against the company's feed, because search results are often weeks old:
in testing, most results were already closed. That's expected; the check is what makes this source usable.

Good: discovers companies. Limits: depends on your agent's search tool (some only search in certain countries), and
search engines index new postings with a delay, so it's a discovery tool, not a freshness tool. With
`--add-companies`, each company found this way joins the watchlist, so the next scan reads its feed directly.

If your agent has no web search tool, turn `web_search` off. Paste links you find instead (`verify <url>`).

## LinkedIn (opt-in)

**Read this before turning it on.** LinkedIn's User Agreement doesn't allow automated access to its site, including
pages you can see without signing in. The kit's LinkedIn option reads only the public, signed-out job pages, slowly
(5 seconds between requests by default), one search at a time, and stops as soon as LinkedIn asks it to slow down
(HTTP 429). It says what it is (a personal job-search tool) rather than posing as a browser, never signs in, and
never uses your account. Even so, using it is your decision and your risk. LinkedIn
may block it at any time, and it's meant for one person's search from their own computer, not for running at scale.

What it adds: postings from companies outside the watchlist, and applicant counts ("<25 applicants"), which the
tracker uses to show less-crowded jobs first. Without LinkedIn, picks sort by grade and post date.

To turn it on: `"sources": {"linkedin": true}` and the `linkedin` block in `search.json` (each location also needs a
`linkedin_query`, as typed in LinkedIn's location box). `titles` become the search keywords. When LinkedIn slows the
scan down, the scan keeps what it found, prints `PARTIAL`, and the next scan catches up. Don't re-run it right away.

A LinkedIn job link the person sends (`linkedin.com/jobs/view/<id>`) can be saved with `post` only when LinkedIn is
on; otherwise ask them to paste the post's text.

## Pasted posts

Always works, for any site: the person pastes the job text (or a link you can read with your own web tool). grade-job
saves it as the job's `post.md`.
