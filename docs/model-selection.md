# Model and reasoning-effort record

| Evidence scope | Model | Reasoning effort | Basis |
| --- | --- | --- | --- |
| Phase 8 documentation session | `gpt-6.3-astra` | `low` | Active Codex chat settings observed during the documentation pass. This is a session snapshot. |
| Earlier planning and Phases 1–7 | Unverified | Unverified | Git records changes and authorship. The available conversation view does not show a model and effort for each historical turn. |

The current setting cannot establish which model produced a previous commit. No model switching, token savings or performance gains are claimed. The project's runtime uses local rules and statistics.

## How work was checked

For this documentation pass the active setting remained in place. The work involved reconciling existing records. Git supplied merge ancestry and immutable commit IDs, and executable tests checked the claims about behavior. These checks are more useful for audit than inferring settings from a commit author.

For future sessions record the visible model and effort at the time of the request, the task constraint, why the setting was selected, checks run and the resulting commit. If a change of setting is necessary, record the observed failure and the outcome after the switch. Preserve only redacted evidence suitable for publication.

## Phase 9 update

The active chat settings observed during document chat development were `gpt-6.3-astra` and `low`. The implementation uses local retrieval by default to avoid requiring a hosted API or a model download. Optional Ollama generation provides a path for free-form answers. The runtime model is selected by the operator.

- `d2787a3` added cited document search. A temporary two-page synthetic PDF was read successfully with pypdf and retained both page references.
- `85876b2` introduced terminal conversations. Model success and failure were simulated. No live Ollama model was installed for generation quality checks.
- `f60b07d` tested session behavior and page numbering. All 50 tests passed with Python 3.15.3. The archived 43-test run covers the earlier Phase 7 application.

## Phase 10 update

The observed chat setting was `gpt-6.3-astra` with `low` effort. The task was to demonstrate personalization without collecting a month of private history. A temporary directory keeps sample edits separate from the working planner. The dashboard uses local excerpts so the demonstration can run without a model download.

- `1de8a7b` isolates a 30-day synthetic scenario and verifies cleanup.
- `3d5c85d` connects the dashboard to local chat. Browser checks exercised sample notes, line citations, a follow-up quiz, clearing chat and a deadline question. Attachment parsing was tested with temporary Markdown data.
- `4ed8cb9` adds study and prediction error charts. The browser showed 300 synthetic minutes across seven days and 19 comparable completed tasks. These values do not measure real student outcomes.

All 54 Python tests passed. Both browser scripts passed Node syntax checks.

## Phase 11 update

The observed session setting was `gpt-6.3-astra` with `low` effort. The task was to verify engineering quality and adaptive behavior. Deterministic synthetic sequences allow before-and-after comparisons without publishing personal records. A fixed machine-speed threshold would be unreliable across hosted runners.

- `899f226` tests legacy state and failed storage writes while retaining the existing JSON format.
- `f1a2e0e` compares predictions with simple baselines using previously observed data only.
- `cc1596f` defines the CI matrix and coverage gate. Local checks passed and the workflow YAML parsed. [Hosted execution subsequently passed](https://github.com/vipulsawant033/self_learning_agent/actions/runs/50602122863).

[Reproduction steps and limitations](quality.md)

## Phase 12 update

The observed session setting was `gpt-6.3-astra` with `low` effort. A versioned Python source ZIP keeps the demo portable without running a public service or bundling an interpreter.

- `87acd84` adds version reporting and a Windows launcher. The version check runs outside the checkout.
- `99a9e5f` packages reviewed files from Git and tests a fresh extraction with Python. The HTTP checks cover assets, synthetic data and a deadline chat response. The Windows double-click path was not separately exercised.
- `7e0bdec` provides submission copy and a timed demo script. The participant still needs to verify account-specific eligibility and the workshop-based deadline.
