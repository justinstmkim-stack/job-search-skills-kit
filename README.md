# Job Search Kit

A set of instructions that turns Claude or ChatGPT into a job search assistant: it gets to know your experience
once, grades job posts against it, tailors your resume to each one without inventing anything, and runs mock
interviews with a scorecard.

I'm Justin S. Kim, a UX researcher. I built this kit for my own job search. There's a demo at
https://jusutaki.me/side-projects/job-search/

## What's in it
| File | What it does |
|---|---|
| `01_intake.md` | The questions that get the assistant to know you. Produces `my_profile.md`. |
| `02_grade_a_job.md` | Pass/fail gates, a short summary of the job, what it screens on next to your evidence, and a rough fit grade. |
| `03_tailor_resume.md` | One-page tailoring where every line traces back to your profile, with an annotated copy. |
| `04_mock_interview.md` | A four-question mock with no interruptions, then a scorecard out of 100. |
| `05_tracker.csv` | A simple application tracker with a one-line job summary per row (open in Google Sheets or Excel). |
| `project_instructions.md` | Paste into your Claude or ChatGPT project's instructions. |
| `TESTING.md` + `examples/` | A made-up resume and job post, and a 20-minute run-through to check the kit works. |

## Set up (about 10 minutes, plus 30–60 minutes for intake)
1. Download this folder (green **Code** button → **Download ZIP**).
2. **Claude:** create a Project. **ChatGPT:** create a Project (or a custom GPT).
3. Paste `project_instructions.md` into the project's instructions.
4. Add files 01–04 to the project's knowledge (Claude: "Project knowledge"; ChatGPT: "Files").
5. Start a chat: "Let's do intake." Save the `my_profile.md` it gives you and add it to the project.
6. Paste a job post. Then "tailor" or "mock".

> **Tip: talk, don't type.** Intake goes much faster if you dictate your answers instead of typing them. Use the
> microphone button in the Claude or ChatGPT app, or your computer's dictation (Mac: press Fn twice; Windows: Win + H).
> Talk the way you'd tell a friend about a project: what happened, who was involved, what changed. Rambling is fine;
> the assistant pulls out the facts and asks about anything that's missing. Most people say far more out loud than
> they'd ever type, and that extra detail is what makes the resume lines and interview answers specific.

## Try it on the sample first

`examples/` has a made-up resume and job post. [TESTING.md](TESTING.md) walks through the whole kit on them in about 20 minutes, with what each step should give you.

## Before you start: two disclaimers
- **The job scan isn't included.** My LinkedIn scanner runs in Claude Code on my own Mac: scheduled scans, local
  scripts, and my own settings. Running something like it would need a separate setup on your own computer. Without
  it, find posts on LinkedIn, HiringCafe or company sites and paste them in.
- **The fit grade is rough.** The pass/fail gates do filter jobs out. The fit score after that (domain, methods,
  level and scope, must-haves covered, and how much the role draws you) is a fairly arbitrary rating. It's there to
  sort the list and to visualize fit, not to measure it. What's worth reading is the job summary and the table of
  what the job screens on next to your evidence.

It never applies or contacts anyone. You review and submit everything yourself.

## Privacy
Your profile holds personal details. Keep it in your own project; don't commit it to a public repository.
