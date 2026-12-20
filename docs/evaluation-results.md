# Evaluation results

The application under test matches [merged Phase 7](https://github.com/vipulsawant033/self_learning_agent/tree/55caab12cd82a45aeb8ccbfc61abfa87f8c1f6d2). Phase 8 added the replay and documentation.

- [43 automated tests passed](../evidence/test-results/tests.txt) with Python 3.15.3.
- The JavaScript syntax check passed with Node 24.24.0.
- [Captured CLI output](../evidence/test-results/schedule.txt) shows the following synthetic comparison.

| Planner and available time | Quiz minutes | Assignment minutes | Quiz shortage | Assignment shortage |
| --- | ---: | ---: | ---: | ---: |
| Original, 90 minutes | 0 | 90 | 45 | 150 |
| Current, 90 minutes | 45 | 45 | 0 | 195 |
| Current, 75 minutes | 45 | 30 | 0 | 210 |

The change protects the nearer deadline. Both 90-minute runs leave 195 minutes of work. The third run removes 18:20–18:35 and preserves the full quiz allocation. The replay also checks that generating a schedule never marks either task complete.

## What remains unmeasured

The example demonstrates a scheduling policy on one controlled input. Personal prediction accuracy and grade improvement have not been established. For a prospective evaluation, save tomorrow's first forecast, record questions the next day and log actual work through completion. Use `python planner.py evaluate` to compare original, raw and recommended errors on the same completed tasks. Report sample sizes, days without observed questions and missing completion times alongside the results.

[Reproduction commands](testing-strategy.md)
