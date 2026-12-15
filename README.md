# Self-Learning Study Planner

*“I have 90 minutes after work. What should I study tonight?”*

This project grew out of balancing a full-time software development job with a BITS WILP master's in AI. A quiz might be due tomorrow, a higher-weight assignment might need several evenings, and a late meeting can take away one of those evenings. The goal is to turn course notices and available hours into a study plan that explains those trade-offs.

**Project stage** — Working local Python CLI for the GeeksforGeeks Build with Codex competition. The four agents are rule-based Python functions. No external packages are required.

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

The planner suggests the mean total time per completed task of the same kind. Suggestions are advisory. Older sessions without task IDs cannot be reliably grouped, so they and partially logged legacy tasks are excluded.

## Development

Run `python -m unittest -v` from the repository root. The CLI lives in `planner.py`, extraction in `notices.py`, planning in `scheduling.py` and JSON persistence in `storage.py`.

## First demo

- [x] Import one course notice and confirm its tasks, dates, and marks.
- [x] Generate a weekly plan around work hours and fixed lectures.
- [x] Add a late meeting and show which study blocks move or no longer fit.
- [x] Log actual study time and see a suggested future estimate.
- [ ] Export the reviewed schedule as an `.ics` calendar file.
