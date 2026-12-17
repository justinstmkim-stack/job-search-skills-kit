---
name: ship-resume
description: Build the final one-page PDF for a pick the user approved in the tracker, from their edits, learn from those edits, open the job post so they can apply, and move the job into the tracker's applications. Use when a tracker comment says "Approved: ship <Company>", for "ship approved", or "ship <company>".
---

# Ship a resume

**"ship approved"** = every `suggestions` doc with `status: "approved"`, one after another.
**From the tracker:** clicking Approve sends a comment to Claude ("Approved: ship <Company> (suggestions/<id>)"). When
one arrives, ship that pick right away and reply in the comment thread with the file path.

## 1. Take the user's version
Read `suggestions/<id>`. If it has `resume_edit`, that's their edited resume: use its summary, bullets, and skills
exactly. Apply `line_comments` / `general_comment` first (sync-tracker); don't ship if one can't be applied.
Skills typed with commas become separate items joined with " · ".

## 2. Apply and learn
Copy their wording into the job's `resume.json` exactly. If they added a fact that isn't in the bank, ask before
shipping and add it once they confirm. Then the **learn once** step in sync-tracker: general preferences become rules
in `profile/resume_rules.md`, applied to other open picks. Tell the user in a short list what you learned.

## 3. Build the final PDF (one page)
The final file never carries the company name (in its name or PDF title), so recruiters see a plain resume:
```bash
osascript -l JavaScript scripts/build_resume.js <folder>/resume.json "<folder>/Resume_<Name>_<Company>_DRAFT.docx"
mkdir -p "<folder>/.export" && cp "<folder>/Resume_<Name>_<Company>_DRAFT.docx" "<folder>/.export/Resume_<Name>.docx"
bash scripts/export_pdf.sh "<folder>/.export/Resume_<Name>.docx" "<folder>/Resume_<Name>.pdf"
cp "<folder>/Resume_<Name>.pdf" "<folder>/.check.pdf" && python3 -I scripts/check_resume.py <folder>
```
`PAGES` must be 1 and the check must pass (their wording wins over style warnings; flag a FAIL their edit caused). If
it runs over a page, shorten their lowest-graded line **and tell them exactly what changed**; never shrink fonts or
margins.

## 4. Show it and open the job
- Send the PDF to the user if a send-file tool is available, and reveal it in Finder: `open -R "<folder>/Resume_<Name>.pdf"`.
- Open the post so they can apply: `open "https://www.linkedin.com/jobs/view/<job id>"` (their default browser). If the
  company's own careers page for this exact role is easy to find (WebSearch `<company> "<exact title>" careers`, keep
  only the company's site or its applicant system: Greenhouse, Lever, Workday, Ashby, SmartRecruiters), open that too
  and save it as `apply_url`.
- **Never click Apply, fill in forms, upload files, or submit anything.** The user applies.
- Unattended runs (scheduled scans): skip opening pages and Finder; the tracker shows the path.

## 5. Record
- `data/seen_jobs.tsv`: status → `shipped`.
- `data/outcomes.tsv` (create with header `job_id	company	role	grade	shipped_on	resume_pdf	lead_lines	outcome	heard_on	notes`):
  one row, outcome `pending`, `lead_lines` = the first summary line's angle + each job's top bullet, as short labels.

## 6. Update the tracker
1. `suggestions/<id>` (read first, merge): `status: "shipped"`, `shipped_at`, `final_pdf_path` (absolute). Keep
   `resume_edit` as is. Mirror `status` in `tracker_meta.json`.
2. Create or update `applications/<id>`: stage `ready`, `origin: "agent"`, company, role, grade, applicants, job_url,
   workplace (if known), `resume_file`, `last_update` and an `updates` entry "Resume ready" (source agent). The inbox
   check, or the user's one click ("I applied"), moves it to `applied`.
