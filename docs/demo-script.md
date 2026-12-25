# Two-minute competition walkthrough

## Demonstrate adaptation in the local planner

1. Run `python planner.py demo` and select **Explore 30-day simulation**.
2. Select day 8 to see the unexpected meeting. Move the urgent assignment to day 8 and apply the changes. Return to day 8 to see the revised blocks and any overdue work.
3. Play the timeline or select day 15 to see the routine change. Expand **Why these suggestions?** and compare the scenario with the baseline.
4. Change the feedback to Helpful or Unhelpful and choose its day. Apply the changes and inspect the later suggestions. Restore defaults to repeat the walkthrough.

The timeline is a deterministic synthetic replay. Forecast matches and effort errors describe this simulation only.

## Try the browser demo in 30 seconds

1. Open the [public ChatGPT Sites demo](https://study-planner-vipul.metricbow256.chatgpt.site/). Tomorrow is already selected. The quiz gets 45 minutes before the meeting, leaving just 15 minutes that morning for the project.
2. Select **Add time**, keep **Available to study** and the selected date, and enter **13:00–13:45**. Save. The header changes to **All work fits your schedule**. The meeting and lecture stay in place.
3. Open **Ask planner** → **Try sample notes** and ask “What is entropy?” Check the references to lines 2 and 3 of `trees.md`. Reload to reset the synthetic data.

![The browser demo adds a study window, recalculates the schedule and answers from sample notes](walkthrough.gif)

## Record the full Python walkthrough

Use `python planner.py demo` with the sample banner visible. Record only the demo window. Keep private notifications, account pages and real course files out of frame.

| Time | Screen action | Talking point |
| --- | --- | --- |
| 0:00–0:15 | Show tomorrow’s schedule. | I balance software work with a master's in AI. When a meeting takes an evening away, I need to know what still fits. |
| 0:15–0:40 | Point to the quiz, busy hour, lecture and 45-minute project shortage. Add availability tomorrow from 13:00 to 13:45. | The planner protects the nearer quiz and shows exactly how much project time is missing. One extra window resolves the shortage. |
| 0:40–0:55 | Refresh tomorrow’s briefing and expand it. | A schedule change invalidates the older briefing. I can refresh it now or run the evening worker. |
| 0:55–1:20 | Open Ask planner, select Try sample notes, ask “What is entropy?” then “Quiz me on that”. | The answers cite the sample file and the follow-up reuses those passages. |
| 1:20–1:40 | Close chat and show estimate error and the learning report. | The demo compares predictions with logged totals. These are synthetic records. The planner can return to original estimates after repeated misses. |
| 1:40–2:00 | Show the evidence pack and scheduling replay output. | Codex helped reproduce a missed quiz, change the scheduling policy and test it. The new policy protects 45 minutes of quiz time without claiming it created more time. |

Before recording again, restart the demo to restore the original scenario.
