# Self-Learning Study Planner v1.1.0

This source candidate adds learning insights, an interactive 30-day simulation, adaptive query predictions and study decision feedback to the local planner.

## Included

- Compare original and recommended effort estimates and inspect the reasons for scheduled tasks.
- Replay synthetic study days with meetings, urgent work, routine changes and feedback.
- Save first forecasts, rate suggestions and compare predictions with observed questions.
- Save study decisions, defer or restore tasks and review subsequent logged work.
- Use keyboard navigation, labelled dialogs and responsive controls on the dashboard and simulation pages.

## Build and verify

From a clean Git checkout, run `python build_release.py`. The script packages the tracked release files at HEAD and verifies an extracted copy before writing the ZIP and SHA-256 file to `dist/`. The archive's REVISION file identifies the source commit.

For a published release, download the ZIP and adjacent checksum from the same release. On Windows compare the output of `Get-FileHash .\study-planner-1.1.0.zip -Algorithm SHA256` with the checksum file. On Linux run `sha256sum -c study-planner-1.1.0.zip.sha256`.

Start with [START_HERE.md](START_HERE.md). Python 3.11 or newer is required. The standard-library demo works without an API key.

## Limitations

The public ChatGPT Sites demo and the published v1.0.0 release retain their earlier features. The local simulation uses synthetic data. Confidence scores are heuristics, and benchmark sequences informed the weights. Later logged work cannot establish that a recommendation caused an outcome.

The planner is intended for a trusted single-user computer. Back up local records before upgrading and use a fresh extraction. The evening worker needs a running process or external scheduler. PDF extraction requires optional pypdf, scanned pages need OCR, and optional Ollama generation is CLI-only.
