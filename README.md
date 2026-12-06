# Self-Learning Study Planner

*“I have 90 minutes after work. What should I study tonight?”*

This project grew out of balancing a full-time software development job with a BITS WILP master's in AI. A quiz might be due tomorrow, a higher-weight assignment might need several evenings, and a late meeting can take away one of those evenings. The goal is to turn course notices and available hours into a study plan that explains those trade-offs.

**Project stage:** First runnable CLI draft for the GeeksforGeeks Build with Codex competition. It uses local JSON data and rule-based agents. The workflow below also describes planned improvements.

## Try the first draft

Requires Python 3.10 or newer. Save a notice as a UTF-8 text file with one event per line. Include an ISO date and time. For example:

```text
Model evaluation quiz - Quiz due 2026-12-10 21:00, 5%, 45 minutes
Classification report - Assignment due 2026-12-13 21:00, 25%, 240 minutes
Weekly class - Lecture 2026-12-09 19:00, 90 minutes
```

Run these commands from the repository root. The tracker shows each extracted item and asks you to approve it before saving.

```bash
python planner.py import-notice notice.txt
python planner.py available 2026-12-08T20:00 2026-12-08T21:30
python planner.py available 2026-12-09T20:00 2026-12-09T21:30
python planner.py priorities
python planner.py plan
python planner.py busy 2026-12-09T20:00 2026-12-09T21:00
python planner.py plan
python planner.py log-work 1 45
```

The CLI saves approved tasks, availability, busy periods, and work history in `study_data.json`. That file stays on your computer. The planner works in 30-minute blocks and reports work it cannot fit before a deadline.

## A week with the planner

Suppose you have a quiz worth 5% of your course grade due Tuesday night and an assignment worth 25% due Friday. The quiz needs 45 minutes of preparation. The assignment needs four hours.

With 90 minutes free on Monday, the planner could reserve **45 minutes for the quiz and 45 minutes to start the assignment**. If a meeting later displaces an assignment block, it would look for another opening before Friday. If only three hours remain for three hours and fifteen minutes of work, it would flag the **15-minute shortfall** so you can decide what to adjust.

## How the three agents work together

| Agent | What it does | What you see |
| --- | --- | --- |
| Course tracker | Extracts assignments, quizzes, and lectures from a course notice. Keeps the original wording alongside dates and marks for review. | A list you can correct before anything reaches your calendar. |
| Priority agent | Ranks approved work by free time before the deadline minus effort remaining. Course-grade weight breaks ties. | A numbered to-do list with the figures behind each priority. |
| Scheduling agent | Requests updated priorities as it fills available blocks around lectures and meetings. | A schedule and any shortfall before each deadline. |

The planner first checks how much free time a task has before its deadline after accounting for the work left. For tasks with similar time pressure, course-grade weight helps break the tie. A notice that says “20 marks” stays recorded as 20 marks until the grading scheme establishes what that means for the final grade.

## What the planner learns

After a study block, you record the time you actually spent. If three comparable problem sets each took 90 minutes against a 60-minute estimate, the planner can suggest reserving 90 minutes for the next one and show the history behind that suggestion. You can override it when the next task looks different.

The evaluation question is simple: **on later assignments, how far are the planner's estimates from the time actually spent?** Comparing that gap with the original estimates gives the learning feature a measurable outcome.

## First demo

- [ ] Import one course notice and confirm its tasks, dates, and marks.
- [ ] Generate a weekly plan around work hours and fixed lectures.
- [ ] Add a late meeting and show which study blocks move or no longer fit.
- [ ] Log actual study time and show how it changes a later estimate.
- [ ] Export the reviewed schedule as an `.ics` calendar file.
