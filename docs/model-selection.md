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
