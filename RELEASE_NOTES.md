# Self-Learning Study Planner v1.0.0

Plan a study evening around work, revise from cited notes and see how forecasts compare with recorded outcomes.

## Included

- An isolated 30-day demonstration, weekly dashboard and terminal commands.
- Deadline-aware scheduling, calendar files and daily briefing preparation.
- Local text retrieval, practice questions and optional PDF and model support.
- Evaluation reports, synthetic benchmarks, tests and the Codex Evidence Pack.

## Download and verify

Choose `study-planner-1.0.0.zip` and the adjacent `.zip.sha256` file from the same release. Compare the hash before extracting. On Windows run `Get-FileHash .\study-planner-1.0.0.zip -Algorithm SHA256`. On Linux run `sha256sum -c study-planner-1.0.0.zip.sha256`. The extracted REVISION file identifies the packaged Git commit.

Start with [START_HERE.md](START_HERE.md). This is a Python source release. Python 3.11 or newer is required. The demo uses the standard library without API keys. The supplied launcher is for Windows. The Python commands work across platforms.

## Limitations

Use on a trusted single-user computer. There is no authentication or cloud sync. The evening worker requires a running process or external scheduler. Recurring events need expansion. PDF extraction requires pypdf and scanned pages need OCR. Optional Ollama generation is CLI-only and live model quality remains unverified. Sample statistics demonstrate behavior under controlled inputs. They cannot predict outcomes for an individual student.
