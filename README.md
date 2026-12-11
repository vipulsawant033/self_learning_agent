# Self-Learning Study Planner

*“I have 90 minutes after work. What should I study tonight?”*

This project grew out of balancing a full-time software development job with a BITS WILP master's in AI. A quiz might be due tomorrow, a higher-weight assignment might need several evenings, and a late meeting can take away one of those evenings. The goal is to turn course notices and available hours into a study plan that explains those trade-offs.

**Project stage:** Design proposal for the GeeksforGeeks Build with Codex competition. This repository currently contains the project brief. The workflow below describes the planned MVP.

## A week with the planner

Suppose you have a quiz worth 5% of your course grade due Tuesday night and an assignment worth 25% due Friday. The quiz needs 45 minutes of preparation. The assignment needs four hours.

With 90 minutes free on Monday, the planner could reserve **45 minutes for the quiz and 45 minutes to start the assignment**. If a meeting later displaces an assignment block, it would look for another opening before Friday. If only three hours remain for three hours and fifteen minutes of work, it would flag the **15-minute shortfall** so you can decide what to adjust.

## Track this week's lectures

Run `python planner.py lectures` to see imported lectures for the current Monday–Sunday week in local time. Use the displayed ID to confirm who taught a class, for example `python planner.py record-lecture 3 held --professor "Dr. Rao"`. You can also record a cancellation with `cancelled`. Lectures stay unconfirmed until you record the outcome. To review an earlier week, run `python planner.py lectures --week-of 2026-12-09`.

## How the four agents work together

| Agent | What it does | What you see |
| --- | --- | --- |
| Course tracker | Extracts assignments, quizzes, and lectures from a course notice. Keeps the original wording alongside dates and marks for review. | A list you can correct before anything reaches your calendar. |
| Priority agent | Ranks approved work by free time before the deadline minus effort remaining. Course-grade weight breaks ties. | A numbered to-do list with the figures behind each priority. |
| Scheduling agent | Requests updated priorities as it fills available blocks around lectures and meetings. | A schedule and any shortfall before each deadline. |
| Lecture tracker | Records the professor and confirmed outcome for each lecture. | A weekly list showing which classes took place, were cancelled, or await confirmation. |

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

