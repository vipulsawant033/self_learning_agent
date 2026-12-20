# Development lifecycle

The [challenge page](https://www.geeksforgeeks.org/build-with-codex-access-code) identifies eight stages from Understand to Automate. These middle labels are the project's own mapping. Development phases often span several stages.

| Stage | What Codex helped do and why | Inspect |
| --- | --- | --- |
| Understand | Read the CLI and trace how the workday example could leave the quiz untouched. | [Problem](problem-statement.md) and [requests](../evidence/prompts/README.md) |
| Plan | Break work into testable pieces. Move interaction memory ahead of the UI so the dashboard could show real predictions. | [PRs 8 and 9](../evidence/pull-requests.md) |
| Design | Separate scheduling from storage and distinguish a forecast from the user's selected estimate. | [Design decisions](design-decisions.md) |
| Build | Implement the CLI, HTTP layer and browser interface in reviewable changes. | [Dashboard commits](https://github.com/vipulsawant033/self_learning_agent/pull/9/commits) |
| Test | Run standard-library tests with controlled dates and isolated files. Exercise logging through a browser with temporary data. | [Dashboard tests](../test_dashboard.py) |
| Debug | Reproduce a missed quiz, change deadline ordering and reuse partial blocks. | [Monday regression](../test_planner.py) |
| Review | Check diffs, branch targets and test results. Publish draft PRs with verification notes and limitations. | [Merge history](../evidence/pull-requests.md) |
| Automate | Build an opt-in evening worker with missed-run recovery and independent local caches. | [Worker tests](../test_briefing.py) |

The participant supplied the academic problem, requested next-day anticipation and chose the phased review workflow. Codex helped inspect code, implement changes, exercise the UI, run tests and prepare GitHub pull requests. The multi-commit preference was introduced before Phase 5. Earlier feature branches often contained a single commit.
