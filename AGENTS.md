# Git workflow

For multi-step tasks, make separate commits as each meaningful step is completed.
Keep each commit focused and include related tests. Write descriptive commit
messages explaining what changed and why so the history tells the story of the
task. Run relevant checks at each step and list the commits in order with short
hashes in the final summary. Keep genuinely small, single-purpose changes together.

## Planner development

- Keep the default runtime local and usable with the Python standard library.
- Run `python -m unittest -v` from the repository root. For dashboard changes also run `node --check web/app.js` and exercise the affected browser controls with temporary data.
- Use temporary directories for scenarios that write planner state. Never commit personal notices, calendar files, study history, briefing caches, access links or private transcripts.
- Preserve the original estimate and first forecast when evaluating later outcomes. Separate synthetic test results from measured user outcomes.
- When changing scheduling, test overlapping windows, partial blocks, cancellations and near deadlines. When changing storage, check older records without the new fields.
- For competition evidence, record the task, observable model and effort settings, alternatives considered, verification and relevant commit. Mark unavailable settings as unknown. Review generated evidence for personal data before publishing.
