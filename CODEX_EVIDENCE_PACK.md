# Codex Evidence Pack
## Self-Learning Study Planner

**GeeksforGeeks × OpenAI · Build with Codex**

A working student has a 45-minute quiz to prepare for and a four-hour assignment. The original planner spent the entire evening on the assignment. Codex helped reproduce the failure, revise the scheduling rule, test it and turn it into a replay that reviewers can run.

**Start here** · [Run the demonstration](docs/deployment.md) · [See the before and after](evidence/test-results/schedule.txt) · [Inspect the repository](https://github.com/vipulsawant033/self_learning_agent)

## Release review

[Start the demo](START_HERE.md) · [Reviewer script](docs/demo-script.md) · [Release notes](RELEASE_NOTES.md)

The [Phase 11 GitHub Actions run](https://github.com/vipulsawant033/self_learning_agent/actions/runs/50602122863) passed. Phase 12 adds two release checks. The local package test ran 62 tests in a fresh extraction, replayed scheduling, ran synthetic benchmarks and verified the temporary dashboard and chat over HTTP.

## Interactive demonstration

Run `python planner.py demo` and follow the [sample dashboard walkthrough](README.md#try-the-interactive-demo). The temporary history and sample notes are synthetic. [Demo checks](test_demo.py) cover isolation, deadline risk, attachment sessions and chart inputs.

## Engineering verification

[Phase 11 quality checks](docs/quality.md) include a 60-test local run and [synthetic comparisons](evidence/benchmark-v1.json) for effort, routine changes and scheduling. The earlier 43-test log remains the historical Phase 7 snapshot.

## Review guide

| Official scoring area | Points | Evidence |
| --- | ---: | --- |
| Lifecycle coverage and depth | 30 | [Eight-stage project mapping](docs/development-lifecycle.md), [merged work](evidence/pull-requests.md) and [change history](CHANGELOG.md) |
| Codex capability use and fit | 25 | [Request excerpts and results](evidence/prompts/README.md), [project instructions](AGENTS.md) and the concrete tool choices below |
| Model and reasoning effort | 20 | [Observed settings and evidence limits](docs/model-selection.md) |
| Working result and engineering craft | 15 | [Architecture](docs/architecture.md), [testing strategy](docs/testing-strategy.md), [test run](evidence/test-results/tests.txt) and [evaluation](docs/evaluation-results.md) |
| Problem and originality | 10 | [Student scenario](docs/problem-statement.md) and [decisions with trade-offs](docs/design-decisions.md) |

Weights come from the [official challenge](https://www.geeksforgeeks.org/build-with-codex-access-code). They are available points, not a self-assessment.

## How Codex contributed

| Development question | Capability and reason | Inspectable result |
| --- | --- | --- |
| Why does the quiz disappear? | Repository reading and shell execution connect the README example to the actual CLI. | [Reproducible replay](evidence/replay.py) |
| How should split sessions affect predictions? | Code editing and tests let the planner sum actual time per completed task and keep a forecast frozen when the user overrides it. | [Effort tests](test_phase2.py) |
| Can a student log time without using a terminal? | Browser interaction exercised a temporary dashboard record. HTTP tests check the API separately. | [Verification notes](docs/testing-strategy.md) and [PR 9](https://github.com/vipulsawant033/self_learning_agent/pull/9) |
| Can tomorrow's information be ready after a missed evening? | A controlled clock exercises date changes and recovery without waiting overnight. | [Worker tests](test_briefing.py) |
| Can reviewers trace each change? | Git branches, focused commits and GitHub draft PRs separate implementation decisions and checks. | [All fifteen merged PRs](evidence/pull-requests.md) |

## Evidence boundaries and handoff

The historical results refer to the application through [Phase 7](https://github.com/vipulsawant033/self_learning_agent/tree/55caab12cd82a45aeb8ccbfc61abfa87f8c1f6d2). The Phase 8 session settings are documented separately. Earlier per-turn model and effort values remain unverified. The development conversation introduced Git instructions before Phase 5. The instructions entered version control during Phase 8.

Before entering through the [official submission form](https://docs.google.com/forms/d/e/1FAIpQLScmhNGybHj5MBDIqfYy_u_bZWBR7xec9_VbiInaSVbRYESVjg/viewform), verify solo eligibility, the deadline one month from the workshop and the exact workshop stage labels. Publish the submission revision with this pack and AGENTS.md. Supply a runnable release or live URL. A localhost address works only on the reviewer's own machine after startup.

## Phase 13 public demo integration

The task was to give judges a direct route from GitHub to the working planner. The README leads with the hosted simulation and retains the Python download for reproducible local runs. A static screenshot and a separate animated walkthrough also support offline review.

Codex used the Sites listing, PowerShell, Git and headless Chrome. Model family was GPT-6, exact model variant and reasoning effort unknown. Commit `5f17aee` captured the synthetic walkthrough and included its assets in future packages. Commit `3e252fe` added the README entry points and benchmark context.

In a fresh browser session the added 45 minutes cleared the shortage and the entropy answer cited lines 2 and 3. All 65 unit tests passed. The downloaded v1.0.0 ZIP matched its published SHA-256 checksum. These checks cover demo behaviour and release integrity only.

## Phase 14 learning insights

The task was to explain local recommendations and visualize changes in outcomes. Codex used Python, JavaScript, Git and Chrome. Model family GPT-6, exact variant and reasoning effort unknown.

Commit `3aad3d6` used saved estimates and first forecasts to avoid hindsight from recomputing predictions. Equal groups of up to seven observations allow sparse histories to be compared without overlapping samples. Commit `24ecf09` added dashboard charts and expandable explanations.

All 67 tests passed. Node checked the dashboard script. With temporary data, Chrome showed the empty state, synthetic labels and task explanations at desktop and mobile widths. Completing the sample project increased the evaluated task count from 19 to 20. These are functional checks using synthetic records.
## Phase 15 adaptive simulation

The task was to build an interactive 30-day replay of scheduling and learning. Codex used Python, JavaScript, Git and Chrome. The observable model was GPT-6 Luna. Reasoning effort and token usage are unknown.

The implementation reuses the local scheduler and forecast rules with an in-memory synthetic history. A deterministic replay allows comparison with a baseline and avoids writing planner records. A purely scripted animation was considered but would not show the planner's actual decisions.

Commit `10a1ccf` added the replay and tests. Commit `ac07d3f` added the timeline, scenario controls, explanations and chart. Verification covered 70 Python tests, JavaScript syntax checks and temporary-data Chrome checks at desktop and mobile widths. The meeting and urgent assignment were also tested on the same day to confirm the deadline shortfall.
## Phase 16 adaptive prediction

The task was to improve next-day topic ranking and compare it with the previous approach. Codex used Python, JavaScript, Git and Chrome. The observable model was GPT-6 Luna. Reasoning effort and token usage are unknown.

Commit `3e43f5c` added recency weighting, routine detection and paired fallback. Commit `bab6d3b` added weekday weighting and chronological synthetic benchmarks. Commit `41ee063` added dashboard forecast saving, feedback and confidence explanations.

The previous ranking remains available for comparison. A fixed half-life was considered, with shorter decay chosen for detected routine changes. The benchmark compares actual rankings before each observed day. The synthetic sequences informed the weights, so the results require prospective validation. The changed-routine selection matched 38/55 days versus 25/55 for the previous ranking. The noisy selection matched 31/55 versus 33/55.

All 78 tests passed. Node checked both dashboard scripts. Chrome exercised saving, rating and refreshing forecasts and the simulation at desktop and mobile widths using temporary records.
## Phase 17 decision feedback

The task was to record study recommendations, collect feedback and show later logged work. Codex used Python, JavaScript, Git and Chrome. The observable model was GPT-6 Luna. Reasoning effort and token usage are unknown.

Commit `b723e81` added decision records and bounded scheduling preferences. Commit `3391752` added dashboard and CLI controls with outcome history. Commit `cbf601f` protected imminent and low-slack deadlines from feedback reordering. A later change records subsecond timestamps for new decisions and work logs.

The implementation uses explicit saves and ratings to avoid recording every dashboard refresh. Outcome counts describe later work without attributing it to feedback. All 86 tests passed. Node checked the dashboard script. Chrome exercised save, helpful, incorrect, reschedule, restore and skip controls with temporary data at desktop and mobile widths.
## Phase 18 accessibility and release

The task was to polish the local interface and prepare the 1.1.0 source release. Codex used Python, JavaScript, Git and Chrome. The observable model was GPT-6 Luna. Reasoning effort and token usage are unknown.

Commit `ca840f1` added keyboard focus, landmarks and responsive controls. Commit `df5749e` fixed duplicate chat and learning label IDs and added page structure tests. Commit `9f3412f` updated release preparation and CI checks.

The existing native dialogs were retained for keyboard interaction. A full accessibility conformance audit remains outside these checks. Chrome exercised the documented controls with temporary data at four viewport widths. All 87 Python tests and three JavaScript syntax checks passed. Local combined statement and branch coverage was 83.2% with Python 3.15 and coverage 7.18.0. A local archive build verified the extracted tests, benchmarks and demo requests. The public release and hosted demo remain unchanged.
