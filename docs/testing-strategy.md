# Verification strategy

Run from the repository root with Python 3.11 or newer. The recorded run used Python 3.15.3 on Windows. Node is only needed for the optional JavaScript syntax check.

```sh
python -X utf8 -m unittest -v
python -X utf8 evidence/replay.py --compare
node --check web/app.js
```

The comparison executes the historical planner from local Git object `4f8f677` in an isolated directory. Use a trusted full clone. For a source archive or shallow checkout omit `--compare`. Both paths run the current CLI with synthetic data in a temporary folder.

| Risk | Check |
| --- | --- |
| Priority inversion and lost minutes | [Scheduling](../test_planner.py) checks partial slots, overlaps and cancellations. |
| Date parsing and hindsight bias | [Effort tests](../test_phase2.py) cover year rollover, held predictions and overrides. |
| A bad import replacing a usable calendar | [Calendar tests](../test_calendar.py) verify malformed snapshots and manual busy time. |
| Repeated questions inflating scores | [Behaviour tests](../test_behaviour.py) check daily counting and frozen predictions. |
| Unauthorized browser writes | [HTTP tests](../test_dashboard.py) exercise the origin check. The 403 in the log is expected. |
| Sleeping through a scheduled run | [Briefing tests](../test_briefing.py) simulate missed runs and cache invalidation. |
| Incorrect model recovery | [Evaluation tests](../test_evaluation.py) check fallback, recovery and inclusion rules. |

The browser check during Phase 5 used a temporary 60-minute study task. Logging 30 minutes changed the session end from 18:00 to 17:30. That observation covers the Phase 5 interface only. The current automated checks do not provide visual regression coverage.
