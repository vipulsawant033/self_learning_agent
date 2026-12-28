# Self-Learning Study Planner

## Review and change study recommendations

Run `python planner.py demo` or open your local dashboard. Use **Save plan to history** to keep the first study block for each task. Under a task, open **Give feedback or change timing** to mark it helpful or incorrect, reschedule it, skip today or restore its schedule.

The **Decisions and feedback** panel shows saved suggestions, changes and work logged later. Ratings can adjust the priority of similar work. The planner protects imminent deadlines and tasks with little spare time. Skipping or rescheduling keeps the original deadline and can create a shortfall.

The CLI supports the same actions.

```sh
python planner.py save-plan
python planner.py decide 1 helpful
python planner.py decide 1 skip
python planner.py decide 1 restore
python planner.py decisions
```

For rescheduling, use `python planner.py decide 1 reschedule --at YYYY-MM-DDTHH:MM` with a future local time before the task deadline. See [decision history and feedback](docs/decision-feedback.md) for details.

## Explore the 30-day simulation locally

Run `python planner.py demo`, open the address printed in the terminal and select **Explore 30-day simulation**. Press **Play** or choose a day on the timeline. Change the meeting, routine, urgent assignment or feedback day and select **Apply changes** to replay the month.

The simulation uses the same Python scheduling and prediction rules as the planner. It compares the scenario with a run without added events. All questions and work durations are synthetic. The simulation keeps its state in memory and leaves your planner records unchanged. The hosted Sites demo does not yet include this page.

[![Try live demo](https://img.shields.io/badge/Try_live_demo-087F71?style=for-the-badge)](https://study-planner-vipul.metricbow256.chatgpt.site/)
[![Download v1.0.0 ZIP](https://img.shields.io/badge/Download_v1.0.0_ZIP-163550?style=for-the-badge)](https://github.com/vipulsawant033/self_learning_agent/releases/download/v1.0.0/study-planner-1.0.0.zip)

[![CI](https://github.com/vipulsawant033/self_learning_agent/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/vipulsawant033/self_learning_agent/actions/workflows/quality.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](START_HERE.md)
[![Coverage threshold 80%](https://img.shields.io/badge/coverage_threshold-80%25-087F71)](docs/quality.md)
[![Release](https://img.shields.io/github/v/release/vipulsawant033/self_learning_agent)](https://github.com/vipulsawant033/self_learning_agent/releases)

*“I have 90 minutes after work. What should I study tonight?”*

This project grew out of balancing a full-time software development job with a BITS WILP master's in AI. A quiz might be due tomorrow, a higher-weight assignment might need several evenings, and a late meeting can take away one of those evenings. The goal is to turn course notices and available hours into a study plan that explains those trade-offs.

## Try it in 30 seconds

1. [Open the live demo on ChatGPT Sites](https://study-planner-vipul.metricbow256.chatgpt.site/). Tomorrow's quiz, meeting and lecture leave the regression project **45 minutes short** across the next two days.
2. Choose **Add time** and keep tomorrow selected. Set **13:00–13:45** and save. Look for **All work fits your schedule**.
3. Select **Ask planner → Try sample notes**. Ask “What is entropy?” and check the cited lines. Reload to start over.

[![Synthetic dashboard showing tomorrow’s quiz, project, team meeting and lecture](docs/dashboard.png)](https://study-planner-vipul.metricbow256.chatgpt.site/)

[Watch the animated walkthrough](docs/demo-script.md) · [Download the Python release and checksum](https://github.com/vipulsawant033/self_learning_agent/releases/tag/v1.0.0) · [Review the Codex evidence](CODEX_EVIDENCE_PACK.md)

| Choose | What you can try | Where data lives |
| --- | --- | --- |
| [Browser demo](https://study-planner-vipul.metricbow256.chatgpt.site/) | A JavaScript simulation with synthetic history, scheduling and sample notes | In the current page until reload |
| [Python dashboard and CLI](START_HERE.md) | Import notices and calendars, log study sessions, evaluate predictions and prepare briefings | Local files for personal use, temporary records in demo mode |

## What the planner learns

The planner compares completed work with original estimates to adjust future recommendations. It can also rank likely questions using past topics and timing. The four planning agents use Python rules and run with the standard library.

```mermaid
flowchart LR
    N[Course notice] --> C[Course tracker]
    C -->|Reviewed tasks| P[Priority agent]
    C -->|Lectures| L[Lecture tracker]
    L -->|Class times| S[Scheduling agent]
    P -->|Ranked tasks| S
    S --> D[Study blocks and shortfalls]
```

In a [90-minute replay](docs/evaluation-results.md), the revised schedule gave the urgent quiz **45 minutes** and the assignment **45 minutes**. The original gave all 90 to the assignment. Both left 195 minutes unfinished.

On [synthetic weekly queries](docs/quality.md), the first suggestion matched **44 of 55** days versus **23 of 55** for the frequency baseline. Reversing the routine halfway reduced matches to **28 of 55**. These simulations measure scheduling and prediction behaviour only.

## Release 1.1.0 preparation

[Start here](START_HERE.md) · [Release notes](RELEASE_NOTES.md) · [Two-minute walkthrough](docs/demo-script.md) · [Submission draft](docs/submission.md)

The published download above is v1.0.0. The current source includes the learning dashboard, adaptive simulation, query prediction and decision feedback. Build the 1.1.0 candidate from a clean Git checkout with `python build_release.py`. It packages the tracked files listed in `release-files.txt` from HEAD, then runs tests, the scheduling replay, benchmarks and HTTP checks in a temporary extraction. Successful builds write the ZIP and SHA-256 file to `dist/`. After any merge, rebuild from the exact commit selected for publication.

See [keyboard navigation and accessibility checks](docs/accessibility.md) for the tested controls and remaining audit limitations.

## Run the Python demo locally

Run `python planner.py demo` and open [the sample dashboard](http://127.0.0.1:8766/). It starts on tomorrow's agenda with a temporary 30-day synthetic history. Stop with Ctrl+C and restart to reset. Your regular planner records stay separate.

1. Notice the 45-minute shortage on the regression project. Add availability tomorrow from 13:00 to 13:45 to make the remaining work fit.
2. Open **Ask planner** and ask “What is due tomorrow?” The deadlines view covers three days starting tomorrow.
3. Select **Try sample notes**, ask “What is entropy?” and then “Quiz me on that”. Check the line citations and use **Clear chat** to remove the session.
4. Review the seven-day chart of dated work logs and the average error bars for completed tasks with saved predictions. These synthetic results illustrate the interface only.

**Attach notes** accepts one trusted UTF-8 text, Markdown or text-based PDF file up to 2 MB. PDFs require optional `pypdf`. A new attachment replaces the current one. The local server removes the temporary file after extraction and keeps excerpts in memory until cleared, evicted or stopped. The server expires idle sessions on the next chat request after 30 minutes and holds up to eight sessions. Closing the dialog alone keeps the chat. Browser chat uses local retrieval, with optional Ollama available through the CLI. Planner topic tracking follows the CLI setting.

## Engineering checks

Run `python benchmark.py` for reproducible synthetic comparisons. See [quality checks and benchmarks](docs/quality.md) for the test matrix, coverage threshold, results and limitations.

## Build with Codex review

[Codex Evidence Pack](CODEX_EVIDENCE_PACK.md) · [Run the demo](docs/deployment.md) · [Architecture](docs/architecture.md) · [Change history](CHANGELOG.md)

Run `python -X utf8 evidence/replay.py` for a short, isolated scheduling scenario. It uses temporary data and verifies what happens when a meeting interrupts the evening. [See the original and revised schedules](evidence/test-results/schedule.txt).

## Chat with your planner and documents

Run `python planner.py chat` and try “Which lectures today?” followed by “And tomorrow?”. With no documents the chat uses the existing five planner topics. The planner understands today and tomorrow. Enable topic tracking only if desired.

For a local document session, use one or more trusted UTF-8 text or Markdown files. Try this from the repository root.

```sh
python planner.py chat docs/problem-statement.md
```

Ask “What happens to the quiz preparation?” or “Explain assignment shortage”. Follow with “quiz me on that” for fill-in-the-blank practice, or “summary” for key excerpts. Use `/reset` to clear document focus, `/planner What is due tomorrow?` for live planner records and `/exit` to finish. For a single search run `python planner.py chat README.md --question "calendar"`.

- The standard-library mode ranks passages by keyword overlap weighted toward distinctive terms. It quotes up to four excerpts with file and line or page references. Follow-ups can reuse the last passage set. The default summary selects excerpts using recurring terms. It can miss paraphrases.
- For text-based PDFs install `python -m pip install pypdf` in your environment. Scans need OCR first. The input limit is 20 MB per file. Use distinct filenames to make citations unambiguous.
- For generated document answers, start Ollama with a downloaded local model and append `--model MODEL_NAME` using its installed name. The client sends the question, previous document question and retrieved excerpts to 127.0.0.1 port 11434. Check the server's privacy settings before using sensitive notes. If unavailable, the CLI shows local excerpts. Verify generated claims against the printed sources.
- Documents stay in session memory. The planner does not save the chat transcript or create tasks from the files. Planner queries can record topic and time when tracking is enabled. Shell history can retain command arguments.

## Open your personalized dashboard

### Explore learning insights in the local checkout

Run `python planner.py demo` from this branch and select **View learning insights**. The hosted simulation and v1.0.0 download predate this feature.

- **Why this plan?** under an upcoming deadline shows the scheduler’s first allocation decision and any effort recommendation saved when the task was added. Free minutes describe capacity at that decision. Later tasks compete for the same time. Scheduling uses the remaining work you recorded.
- **Estimate error** compares the original and recommended minutes with logged work on the same completed tasks. Lower is better. The synthetic example starts with 19 eligible tasks. Mark the regression project complete to see the count increase to 20.
- **Tomorrow’s first suggestion** scores the first topic of each saved forecast against questions observed that day. The synthetic history has 12 matches across 30 observed days. To evaluate your own forecasts, run `python planner.py tomorrow` and record questions the following day with `ask`. Results appear after that day ends.

The charts compare equally sized groups of up to seven tasks or observed days at each end of the history. They require two observations. Middle records contribute to overall metrics. A change can reflect different tasks or routines, so use the sample sizes when interpreting it.

### Start a personal dashboard

From the directory containing your planner data, run

```sh
python planner.py dashboard
```

Open [the local dashboard](http://127.0.0.1:8765/) and keep the terminal running. Use `--port 8766` if needed. Press Ctrl+C to stop the server. It listens on this computer only, without a login. Use it on a trusted machine.

1. Select **Me** to set your display name.
2. Pick a day and use **Add task** for a quiz, assignment or lecture. Times use your local clock. Your entered duration is used for scheduling.
3. Use **Add time** to mark availability or busy time. The agenda combines adjacent study blocks for the same task. Orange dots indicate scheduled events.
4. Check deadlines for missing study time. Use **Log work** to update progress. Logging all remaining minutes completes the task. For overruns use the CLI with `--remaining`.
5. Expand tomorrow’s questions to see the reasons and matching information. The dashboard previews forecasts without adding query history. Run `python planner.py tomorrow` to save a forecast for evaluation.

The dashboard shares `study_data.json` and calendar refresh settings with the CLI. Refresh the browser after CLI changes. Avoid simultaneous edits from the CLI and dashboard.

## Evaluate results and improve future predictions

Run `python planner.py evaluate` or open **Learning report** on the dashboard. Both views use the same local records. Reading the report never changes them.

| Measure | How to read it |
| --- | --- |
| Effort | Mean absolute error in minutes for the same completed tasks. Lower is better. Compare the original estimate, saved recommendation and raw model before fallback. Custom overrides do not replace the saved prediction. |
| Questions | Days with a matching first choice or any matching suggestion, out of finished forecast days with recorded queries. Repeated questions count once. |
| Deadlines | Completed by the due minute divided by all assessed deadlines that have passed, including late and overdue tasks. Older completions without timestamps are excluded. Logging time is used as the completion time. |
| Schedule | Minutes the current plan fits before future deadlines divided by remaining minutes for that work. This measures capacity, not whether sessions were attended. |

The report covers all available history. Adaptation uses recent outcomes only.

- For a new estimate the planner checks up to eight comparable completed tasks with saved predictions, ordered by their final work log. With at least three results it retains the original estimate if the raw model had greater total absolute error. It keeps saving the raw candidate so it can switch back when results recover. This affects future suggestions only. Dashboard task entry continues to schedule your entered duration.
- For each predicted topic the planner checks up to eight past observed forecast days containing that topic. With at least three results it multiplies the ranking score by 0.75 plus half the observed hit rate. The adjustment stays within 25% either way. These are ranking weights, not probabilities.
- Run `python planner.py tomorrow` to save a first forecast and use `ask` or opt-in command tracking on the next day. Dashboard previews and background briefings do not create evaluation records. Use `log-work` or the dashboard to record actual minutes.

These rules are safeguards, not evidence of improved personal accuracy. Compare the reported errors and sample sizes as your history grows.

## Prepare your daily briefing in the background

Run the dashboard and worker together from your planner directory.

```sh
python planner.py dashboard --brief-at 21:00
```

Open [the dashboard](http://127.0.0.1:8765/) and look under **Daily briefings**. You can also use **Prepare** or **Refresh** without running the worker. Reload the page to see a new background result.

The worker checks once a minute while the process is running. It prepares today on startup if missing, then prepares tomorrow at or after the chosen local time. It retries failed runs and refreshes changed records. If the computer sleeps through the evening, the next check after midnight creates a current-day briefing from the remaining plan. A catch-up briefing omits predictions that would require knowing yesterday's habits in advance.

The evening briefing includes likely questions, lectures, planned study blocks, upcoming deadlines, revision prompts, progress and outstanding scheduling shortfalls. It reflects the plan at preparation time. Preparing a briefing leaves your interaction history and forecast evaluation unchanged.

| Command | Purpose |
| --- | --- |
| `python planner.py prepare` | Prepare tomorrow immediately |
| `python planner.py prepare --today` | Rebuild today's remaining agenda |
| `python planner.py briefing` | Read today's saved briefing |
| `python planner.py briefing --tomorrow` | Read tomorrow's saved briefing |
| `python planner.py briefing-worker --at 21:00` | Run the worker without the dashboard |
| `python planner.py briefing-worker --at 21:00 --once` | Check once and exit, suitable for an external scheduler |

Use Ctrl+C to stop a running worker. No startup service is installed. For Windows Task Scheduler, use the Python executable as the program, `"D:\self learning agent\planner.py" briefing-worker --at 21:00 --once` as arguments and the folder containing your planner data as **Start in**. Set the trigger to 21:00 local time and enable missed-start recovery if desired.

Two alternating local files named `study-briefing-0.json` and `study-briefing-1.json` hold private study information. They are ignored by Git. A change to planner data marks older results stale. Use `memory clear --yes` only if you also want to erase query history and feedback. Stop the worker first to keep it from regenerating the files.

## Learn daily habits and predict tomorrow's questions

```sh
python planner.py ask "Which lectures do I have tomorrow?"
python planner.py ask "What should I study tonight?"
python planner.py tomorrow
python planner.py feedback plan useful
python planner.py query-accuracy
```

`ask` answers from local planner records. It saves the topic, local timestamp and an ID in `study_data.json`. The question text is discarded by the planner, though your shell may keep command history. Use `--topic` to choose lectures, deadlines, plan, revision or progress explicitly. Questions use today unless they include “tomorrow”. Deadlines cover three days from that date, revision lists the previous day's confirmed lectures, and progress shows current task totals. Answers are limited to these views.

`tomorrow` ranks up to three likely questions and prepares the matching information on demand. The predictor uses up to 56 days of topic history, counting each topic once per day. Recent days carry more weight. Matching weekdays, topics that followed similar days, planner context and feedback also influence the ranking. When the topic mix or weekday pattern changes, the predictor gives recent days more weight.

The local dashboard shows candidate confidence on a 0–100 heuristic scale, the number of active days and whether the previous ranking was used. The score combines the leading topic's support and its margin over the next topic. It is not a calibrated probability. With limited evidence or close scores, the planner uses the previous ranking when available. It also falls back when the candidate loses to the previous ranking by at least two matches over the latest eight paired observed days, with at least five required.

Use **Save forecast** in the dashboard or run `python planner.py tomorrow` to save the first forecast for tomorrow. The dashboard lets you rate saved suggestions. To measure results, record questions on the following day with `python planner.py ask "What is due tomorrow?"`. The dashboard preview alone does not save a forecast.

Run `python prediction_benchmark.py` for the synthetic comparison. See [prediction evaluation](docs/prediction-evaluation.md) for results and limitations.

Rate a topic shown in the latest forecast with `feedback TOPIC useful` or `feedback TOPIC irrelevant`. One rating per forecast day and topic can be revised. The latest five ratings per topic within the window affect its rank. The first forecast for each date stays fixed for evaluation. After that date ends, `query-accuracy` reports how often the first or any predicted topic appeared among that day's recorded queries. Days without recorded questions are excluded.

### Control query memory

```sh
python planner.py memory track on
python planner.py memory list
python planner.py memory correct 2 revision
python planner.py memory forget 2
python planner.py memory track off
python planner.py memory clear --yes
```

Automatic tracking starts off. When enabled, successful `plan`, `priorities`, `lectures` and `accuracy` commands also count as queries. Explicit `ask` commands always record their topic. Corrections and deletions affect future rankings and observed outcomes. Forecast snapshots and feedback remain until cleared. The 56-day window limits learning only. Clear removes all query records, feedback and forecasts and turns tracking off while retaining tasks, work logs and calendar settings.

## Try the planner

Save one item per line in `notice.txt`, for example

```text
AI Quiz 2099-01-06 23:59 5% 45 min
ML Assignment 2099-01-09 23:59 25% 4 hours
```

Use local dates and times. A date alone means midnight at the start of that day. Use one duration in minutes or hours per item. The default is 60 minutes. Review each item with y or n. To correct a rejected item, edit the source and import only the corrected line.

```sh
python planner.py import-notice notice.txt
python planner.py available 2099-01-05T18:00 2099-01-05T19:30
python planner.py priorities
python planner.py plan
python planner.py busy 2099-01-05T18:20 2099-01-05T18:35
python planner.py plan
```

Run commands from the same directory because the planner saves `study_data.json` there. Planning uses future availability only, merges overlaps and excludes meetings and non-cancelled lectures. Blocks last up to 30 minutes. Planning does not mark any work complete.

## Calendar integration and reminders

After adding tasks and availability, import a local calendar snapshot, review the plan and export study blocks.

```sh
python planner.py import-calendar meetings.ics
python planner.py plan
python planner.py export-calendar reviewed.ics --reminder 15
```

Each import replaces the previous imported busy times. Manual busy windows and lectures stay in place. Only intervals are saved. Import an updated snapshot after a meeting moves or is cancelled. The planner recalculates the remaining work and prints changed schedules and any shortfall. To combine several calendars, supply one combined snapshot.

Use one-off events with whole-minute start and end times, or all-day events. Cancelled and transparent events do not block study. UTC times convert to local time. Named IANA zones require system time zone data or the optional `tzdata` package. Expand recurring meetings into individual events before importing. Recurrence rules and duration-only events are unsupported.

### Keep a local schedule up to date

```sh
python planner.py auto-calendar on --reminder 10
python planner.py busy 2099-01-05T18:30 2099-01-05T19:00
python planner.py auto-calendar off
```

Turning this on writes `study-plan.ics` immediately and refreshes it when the CLI saves changes, including logged work, new meetings and lecture cancellations. Run the on command again to refresh after time passes. Turning it off keeps the last file. One-time exports require a new filename.

Exported times use the calendar app's local clock. Each study block contains a display alarm set by default to 15 minutes before it starts. Use `--reminder 0` to disable alerts. Open the file in a calendar app that honors imported alarms. A one-time import will not follow file changes. Use a dedicated calendar and replace its old events when importing a revised plan to avoid duplicates. There is no background service or live account sync.

## English notices

The offline parser accepts one item per line. For example

```text
[Machine Learning] Problem set 2 due tomorrow at 8:30 pm, 10 percent, 1.5 hours
AI Quiz next Friday at noon, 20 marks, 45 minutes
[Statistics] Lecture on January 12, 2099 at 10 am, 90 min
```

Use a bracketed subject for reliable grouping. Otherwise the text before the task keyword becomes the subject. Homework and problem sets count as assignments. Today and tomorrow use the local import date. A weekday with or without “next” means its next occurrence strictly after today. Month names require a year. Use one local time and one numeric duration. Check the preview before accepting, especially for prose outside these patterns. The parser does not interpret arbitrary emails or time zones.

## A week with the planner

Suppose you have a quiz worth 5% of your course grade due Tuesday night and an assignment worth 25% due Friday. The quiz needs 45 minutes of preparation. The assignment needs four hours.

With 90 minutes free on Monday, the planner could reserve **45 minutes for the quiz and 45 minutes to start the assignment**. If a meeting later displaces an assignment block, it would look for another opening before Friday. If only three hours remain for three hours and fifteen minutes of work, it would flag the **15-minute shortfall** so you can decide what to adjust.

## Track this week's lectures

Run `python planner.py lectures` to see imported lectures for the current Monday–Sunday week in local time. Use the displayed ID to confirm who taught a class, for example `python planner.py record-lecture 3 held --professor "Dr. Rao"`. You can also record a cancellation with `cancelled`. Lectures stay unconfirmed until you record the outcome. To review an earlier week, run `python planner.py lectures --week-of 2026-12-09`.

## How the four agents work together

| Agent | What it does | What you see |
| --- | --- | --- |
| Course tracker | Extracts assignments, quizzes, and lectures from a course notice. Keeps the original wording alongside dates and marks for review. | A preview to accept or reject. |
| Priority agent | Ranks work by earliest deadline, then least slack, then highest grade percentage. | A numbered to-do list with the figures behind each priority. |
| Scheduling agent | Requests updated priorities as it fills available blocks around lectures and meetings. | A schedule and any shortfall before each deadline. |
| Lecture tracker | Records the professor and confirmed outcome for each lecture. | A weekly list showing which classes took place, were cancelled, or await confirmation. |

Slack is the free time before a deadline minus the task's remaining effort. Each task's displayed capacity includes time other tasks may also need. Run `plan` to see actual allocations and shortfalls. Raw marks do not count as percentages.

## What the planner learns

Use `python planner.py log-work 1 30` to log 30 minutes on task 1. By default, reaching the estimate completes the task. Add `--done` to finish early or `--remaining 40` to specify that 40 minutes still remain after this session.

For a new quiz or assignment the planner looks for completed tasks of the same kind and subject, ignoring case. If none match it uses that kind across subjects. Phase 1 records without subject labels contribute to this wider group. Sessions without task IDs and partially logged legacy tasks are excluded.

The prediction multiplies the original minutes by total actual minutes divided by total original minutes in that group. If 60 minutes of planned work took 90 minutes, a new 40-minute estimate becomes 60 minutes. Even one completion can influence a prediction. During import, use `y` to schedule the prediction, `o` for the original estimate, a positive integer for a custom duration or Enter to skip. With no history or for lectures, `y` accepts the original duration.

### Check prediction accuracy

```sh
python planner.py accuracy
python planner.py accuracy --subject "Machine Learning"
```

Both figures measure average absolute error in minutes on the same completed tasks. Lower is better. Predictions are saved before work starts, including when overridden. Tasks without a saved prediction are excluded. Log overruns with `--remaining` if the task is still unfinished when its planned time runs out.

## Development

Run `python -m unittest -v` from the repository root. The CLI lives in `planner.py`, extraction in `notices.py` and `notice_dates.py`, effort prediction and evaluation in `learning.py`, planning in `scheduling.py`, calendar exchange in `calendar_io.py` and JSON persistence in `storage.py`.

## First demo

- [x] Import one course notice and confirm its tasks, dates, and marks.
- [x] Generate a weekly plan around work hours and fixed lectures.
- [x] Add a late meeting and show which study blocks move or no longer fit.
- [x] Log actual study time and see a suggested future estimate.
- [x] Export the reviewed schedule as an `.ics` calendar file.
