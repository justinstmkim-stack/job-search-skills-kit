# Which AI to use

The kit is free and doesn't come with an AI. You run it in one you already have. This page helps you pick an app, the
settings to turn on, and which model to use for each step.

Prices and limits were checked on **December 18, 2026**, on the official pages linked at the end. They change often, so
look again before you pay for anything.

## The short answer

- **You want a tracker page, or scans that run by themselves:** use an **agent app**, an AI app that works in a folder on
  your computer, such as Claude Code or Codex.
- **You have a chat and that's it:** use the chat. All six steps work in Claude, ChatGPT or Gemini, on a free plan too.
  You ask for each step and review it right there.
- **You're not sure:** start with the one you already have. Your experience bank is plain text, so you can take it with
  you if you switch.

## Agent app or chat

| | Agent app | Chat |
|---|---|---|
| **1. Intake** | Saved in your folder and read every time | Saved in one notes file. Attach it next time, or keep it in a project |
| **2. Scan** | Reads every company career page on your list, searches the web, checks each link is still open, remembers what you've seen | Searches the web when you ask and shows what it finds. You can also paste any post |
| **Schedule** | Yes: twice a day, or any times you choose | No. You ask when you want a scan |
| **3. Grade and tailor** | Grade, table and one-page resume. A script fails any number, title or date that isn't in your bank | Grade, table and one-page resume. The AI checks itself, so read every number |
| **4. Review** | A page with the grades and the resume to edit, or in the chat if you prefer | In the chat: ask for changes, or share your own PDF or edited text |
| **Final PDF** | Built for you and checked to be one page | Built for you if your chat can make files. If not, it lists what to change in your own document |
| **5. Track** | On the page, by hand or from your email | A table in your notes file. You say what's new. Some chats can read your email if you connect it |
| **6. Mock interview** | Yes. New facts go into your bank | Yes. New facts go into your notes file |

## The apps

| App | Cost | What to know |
|---|---|---|
| **Claude Code** (agent app) | Included in Claude Pro, $20 a month or $17 a month paid yearly. Not in the free plan | The app this kit was built and tested in. Scheduled scans run while the app is open and the computer is awake; a missed one runs once when it can |
| **Codex** (agent app) | Included in ChatGPT: Free (limited), Go at $8, Plus at $20 a month | Reads the same skill files. Scheduled tasks are listed from Plus up. The kit hasn't been tested in it yet |
| **Antigravity** (agent app, from Google) | Free plan with a weekly limit, and paid plans | Reads the same skill files. Not tested yet |
| **Grok Build** (agent app, formerly Cursor) | Free plan with few agent requests, and paid plans | Reads the same skill files. Not tested yet |
| **Claude** (chat) | Free or paid | Free includes web search, making files, and up to 5 projects |
| **ChatGPT** (chat) | Free or paid | Free includes web search, 3 file uploads a day, and 5 files in a project. Paste text instead when you run out of uploads |
| **Gemini** (chat) | Free or paid | The free app can hold less text at once (32k tokens, against 128k or more on paid plans), so start a new chat for each job |

On a free plan you'll reach a limit sooner. Do one job per chat, and ask for your updated notes file before you stop.

## Settings worth turning on

| Setting | Where | Why |
|---|---|---|
| **Web search** | Every app | The scan needs it |
| **A project** | Claude, ChatGPT | Keep `chat-mode.md` and your notes file in it, and every new chat starts with them |
| **Dictation** | Every app | Intake and mock interviews are faster out loud, and you'll say more |
| **More thinking** (in Claude, the Effort setting) | Any app that lets you choose | High for tailoring and mock interviews, low or medium for routine steps. More thinking uses up your limit faster |
| **File creation** (code execution in Claude's settings) | Claude chat | Lets it hand you a finished PDF or Word file |
| **Email connector,** read-only if there's a choice | Any app that has one | Keeps application stages current without you typing |

## Which model for which step

A rule of thumb from building this, not a test result: use a stronger model where the words matter, and a faster one
where it mostly runs scripts and sorts.

| Step | Model | Why |
|---|---|---|
| 1. Intake | Stronger | It has to ask good follow-up questions |
| 2. Scan, and scheduled runs | Faster | Mostly runs scripts and reads results, and it runs often |
| 3. Grade | Either | The faster one is fine for sorting a long list |
| 3. Tailor | Stronger | Every line has to be true, specific and short |
| 4. Review | Either | It builds the PDF from what you approved |
| 5. Track | Faster | Sorts emails into stages |
| 6. Mock interview | Stronger | Feedback only helps if it's sharp |

In Claude, pick Opus for the stronger one and Sonnet for the faster one. Other apps use different names, so look for
how each model is described in the model menu. If you only have one model, use it for everything.

## Adding the kit

The README has the [steps, starting with the download](../README.md#get-started). In short:

| App | How |
|---|---|
| Claude Code | Copy the folders in `skills/` into `.claude/skills` in your job search folder. Or, in a terminal: `/plugin marketplace add justinstmkim-stack/job-search-skills-kit`, then `/plugin install job-search@job-search-skills-kit` |
| Codex, Antigravity, Grok Build | `npx skills add https://github.com/justinstmkim-stack/job-search-skills-kit`, or copy the folders in `skills/` into `.agents/skills` in your job-search folder |
| Any chat | Attach [chat-mode.md](../skills/job-search-start/chat-mode.md) and your resume, and say "start" |

Then say "Start my job search" in an agent app. Setup looks at what your app can do and tells you what's different
before it asks you anything.

## True of every AI

- It makes mistakes and sounds sure about them. Read every resume line before you send it. You know your work; it doesn't.
- Its grade is an opinion. It isn't what a company's hiring software will say, and no tool can promise an interview.
- What you type or attach goes to the company that runs the AI. Check its data settings, and leave out anything private
  about the people and companies you've worked with.

## Sources

Claude: [plans](https://claude.com/pricing),
[model, effort and thinking settings](https://support.claude.com/en/articles/8664678-which-claude-model-should-i-use),
[choosing a model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model),
[skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude),
[scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks). OpenAI:
[Codex plans](https://chatgpt.com/codex/pricing/), [Codex skills](https://learn.chatgpt.com/docs/build-skills),
[file uploads](https://help.openai.com/en/articles/8555545-file-uploads-faq),
[projects](https://help.openai.com/en/articles/10169521-projects-in-chatgpt). Google:
[Gemini limits](https://support.google.com/gemini/answer/16275805), [Antigravity plans](https://antigravity.google/pricing),
[Antigravity skills](https://antigravity.google/docs/skills). Grok Build: [plans](https://grok.com/pricing),
[skills](https://docs.grok.com/build/agents-window/skills).
