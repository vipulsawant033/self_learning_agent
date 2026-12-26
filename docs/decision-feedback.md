# Study decisions and feedback

## Save and review

The dashboard saves recommendations only when you select **Save plan to history** or act on a task. Each saved proposal contains the first scheduled block for that task and the reason given at the time. Repeating the same saved block on the same day does not create a duplicate proposal.

Use **Give feedback or change timing** on a pending task to rate it, defer it or restore it. A rating requires a scheduled block. Rescheduling sets the earliest start, which must be before the existing deadline. Skipping defers the task until the next local midnight. Restore removes the active deferral. These actions preserve the task's estimate and deadline.

The history keeps earlier actions when a rating changes. The latest rating per task and day is used for scheduling. Ratings from the last 14 days affect similar work by kind and subject, with a maximum priority adjustment of 15 minutes. Tasks due within an hour or with less than 30 minutes of spare capacity keep their protection. A task without a subject uses ratings for its kind.

## Read the outcomes

The history shows work logged after each saved decision. The summary counts each rated task once, starting at its first rating. Completed later means the task has a recorded completion time after that rating. These observations cannot establish whether feedback caused the work. Older logs recorded only to the minute can leave same-minute ordering unknown.

History is stored in the local planner file after an explicit action. Older files without decision history continue to work. Keep the file private. The demo uses temporary synthetic records that disappear when the server stops.

## Try it

1. Run `python planner.py demo` and open the printed address.
2. Save the plan, then rate a scheduled task. Expand **Why this plan?** to inspect the next allocation.
3. Reschedule the task or skip today. Review the updated blocks and any shortfall. Restore the schedule to remove the deferral.
4. Log work and review the later minutes in **Decisions and feedback**.

Run `python planner.py decisions` for the full history. The dashboard shows the latest 20 entries.
