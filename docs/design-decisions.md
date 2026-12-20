# Design decisions and trade-offs

## Protect the nearest deadline

Ranking by available minutes minus remaining effort gave all 90 minutes to the assignment. [PR 5](https://github.com/vipulsawant033/self_learning_agent/pull/5) made the deadline the first sort key, then used slack and percentage weight for ties. It also reused minutes left by short tasks. This policy favors nearer work even when a later task carries more marks. It does not optimize expected grades.

## Separate prediction, choice and outcome

The student may override a suggestion. The planner saves the original estimate and recommendation before work starts. Session totals become the observed effort only when work finishes. Recording the raw candidate during fallback lets the system detect recovery. [Evaluation tests](../test_evaluation.py) cover both directions.

## Limit personal data

Query memory stores timestamps and topic labels. The CLI supports correction and deletion. Shell history may still contain typed questions. Local notices and briefings can contain personal information, so use synthetic examples for public demonstrations.

## Make forecasts reproducible

The first prediction for a date remains fixed for scoring. A later preview can change, and a day with no recorded questions has no observed target. The planner excludes such days. This makes results dependent on which questions the user records.

## Keep preparation local

A worker can prepare tomorrow's information while the dashboard runs. A separate cache prevents the worker from replacing task records. Sleep or shutdown may delay runs. An external scheduler can invoke a one-time check. No scheduler is installed automatically.
