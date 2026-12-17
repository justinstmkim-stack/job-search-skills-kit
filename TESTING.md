# Try it before you use it on your own search

The `examples/` folder has a made-up resume (Alex Rivera) and a made-up job post (Lumen Bank). Run the kit on them first, in a fresh project, to see that it works and what to expect. Nothing in them is real.

## Run through (about 20 minutes)

1. Make a new Claude Project or ChatGPT Project and set it up as the README says.
2. **Intake.** Say: "Start intake. Here is my resume:" and paste `examples/sample_resume.md`. Answer a few questions as Alex (make things up), then ask for the experience bank.
   - ✅ It asks questions in parts and doesn't invent numbers that aren't in the resume.
   - ✅ The bank lists each project with its facts and an impact level.
3. **Grade a job.** Paste `examples/sample_job_post.md` and say "Grade this job."
   - ✅ Gates come first. All should pass (senior research role, Chicago hybrid, no hard requirement Alex can't meet).
   - ✅ Then a 2–3 sentence job summary with no opinion about fit.
   - ✅ Then the table: weight, what they screen on, Alex's evidence, match. Expect strong matches on mixed methods and presenting to leaders, a strong or partial on fintech (Northwind Pay), and partial on SQL.
   - ✅ The rough grade comes last with its math. Somewhere around a B or A is reasonable; the exact number doesn't matter.
4. **Tailor.** Say "Tailor my resume for this job."
   - ✅ Every line traces back to the bank. No new numbers, titles or tools.
   - ✅ Each line has a grade and a short note on which ask it answers.
5. **Mock interview.** Say "Mock interview for this job." Answer the 4 questions badly on purpose once.
   - ✅ No feedback until all 4 are done, then scores, cuts, rewrites and one habit to fix.
6. **Tracker.** Ask for a tracker row and paste it into `05_tracker.csv`.
   - ✅ The row has a one-line job summary and the right columns.

If a check fails, tell the assistant what it got wrong. It should add a rule to `my_rules.md` and follow it next time.

When it all looks right, start a new project with your own resume.
