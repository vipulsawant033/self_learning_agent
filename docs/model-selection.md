# Model and reasoning-effort record

| Evidence scope | Model | Reasoning effort | Basis |
| --- | --- | --- | --- |
| Phase 8 documentation session | `gpt-6.3-astra` | `low` | Active Codex chat settings observed during the documentation pass. This is a session snapshot. |
| Earlier planning and Phases 1–7 | Unverified | Unverified | Git records changes and authorship. The available conversation view does not show a model and effort for each historical turn. |

The current setting cannot establish which model produced a previous commit. No model switching, token savings or performance gains are claimed. The project's runtime uses local rules and statistics.

## How work was checked

For this documentation pass the active setting remained in place. The work involved reconciling existing records. Git supplied merge ancestry and immutable commit IDs, and executable tests checked the claims about behavior. These checks are more useful for audit than inferring settings from a commit author.

For future sessions record the visible model and effort at the time of the request, the task constraint, why the setting was selected, checks run and the resulting commit. If a change of setting is necessary, record the observed failure and the outcome after the switch. Preserve only redacted evidence suitable for publication.
