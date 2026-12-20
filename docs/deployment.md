# Try the hosted demo or run the planner locally

The [public ChatGPT Sites demo](https://study-planner-vipul.metricbow256.chatgpt.site/) simulates the planner in JavaScript with synthetic data. [Try the 30-second walkthrough](demo-script.md). Reloading resets changes. Use the [Python release](https://github.com/vipulsawant033/self_learning_agent/releases/tag/v1.0.0) for persistent records, calendar imports and evaluation.

## Local setup

Use a trusted checkout with Python 3.11 or newer. This guide assumes the repository root as your working directory. Use a fresh checkout for a demonstration so your real study history stays private.

## Fastest demonstration

```sh
python -X utf8 evidence/replay.py
```

The script creates temporary notices, accepts them through the CLI, adds availability, inserts a meeting and verifies both plans. To include the original planner, use the [comparison instructions](testing-strategy.md).

## Interactive walkthrough

```sh
python planner.py dashboard --brief-at 21:00
```

1. Open [the dashboard](http://127.0.0.1:8765/) on the same computer. Set a display name with **Me**.
2. Select tomorrow. Add a 45-minute quiz due at 21:00 and a 240-minute assignment due two days later.
3. Add study time on the selected day from 18:00 to 19:30. Check the assignment shortage of 195 minutes.
4. Add busy time from 18:20 to 18:35. Check that the quiz still fits and the shortage rises to 210 minutes.
5. Prepare tomorrow's briefing and expand it. Try logging 30 minutes on the quiz and check progress. The learning report shows missing evidence until enough outcomes exist.

Stop with Ctrl+C. The optional worker runs only while the process is alive. For a port conflict add `--port 8766` and open the printed address. Named calendar time zones may require optional `tzdata` on Windows. Keep this single-user server on loopback. It has no account authentication.

This guide describes a source checkout. A published release or live submission URL is a separate deliverable.
