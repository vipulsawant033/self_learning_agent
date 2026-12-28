# Self-Learning Study Planner 1.1.0

[Open the browser demo](https://study-planner-vipul.metricbow256.chatgpt.site/) · [Watch the walkthrough](docs/demo-script.md) · [Get the published v1.0.0 release](https://github.com/vipulsawant033/self_learning_agent/releases/tag/v1.0.0)

This guide covers the 1.1.0 source candidate. Its local dashboard includes learning insights, a 30-day simulation, forecast feedback and decision history. The hosted demo remains at its earlier version.

The browser demo resets on reload. To keep your own study history, use the personal dashboard described below.

## Start in two minutes

1. Install Python 3.11 or newer. Extract the entire ZIP into a writable folder.
2. On Windows double-click **Start-Demo.cmd**. Alternatively, open a terminal in the extracted folder and run `python planner.py demo` (use `python3` where appropriate).
3. Open [the demo](http://127.0.0.1:8766/) in the same computer's browser. Leave the terminal running. If the port is occupied, use `python planner.py demo --port 8767` and the address it prints.
4. Choose **Ask planner**, then **Try sample notes**. Ask “What is entropy?” and follow with “Quiz me on that”.
5. Stop with Ctrl+C. Restart to reset the temporary sample history.

For personal use, run `python planner.py dashboard` and open [your dashboard](http://127.0.0.1:8765/). Data is written to the current directory. Keep it private and back it up before upgrading. Use a fresh extraction for updates. Avoid simultaneous edits from the dashboard and CLI.

[Demo script](docs/demo-script.md) · [Evidence pack](CODEX_EVIDENCE_PACK.md) · [Full manual](README.md) · [Release notes](RELEASE_NOTES.md)
