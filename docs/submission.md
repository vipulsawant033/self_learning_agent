# Competition submission draft

**Live Project URL / Runnable Release Link**

https://study-planner-vipul.metricbow256.chatgpt.site/

[Download v1.0.0 and its checksum](https://github.com/vipulsawant033/self_learning_agent/releases/tag/v1.0.0) · [Source code](https://github.com/vipulsawant033/self_learning_agent) · [Animated walkthrough](demo-script.md)

**Project name** — Self-Learning Study Planner

**One-line pitch** — A local study assistant that protects urgent deadlines, learns from actual study sessions and prepares tomorrow's likely questions.

## Project description

While working full time and pursuing a master's in AI, I had a recurring decision to make. With 90 minutes left after work, should I start a large assignment or prepare for a quiz due tomorrow?

My first planner gave the assignment all 90 minutes. I used Codex to reproduce that mistake, protect the earlier deadline and turn the scenario into a repeatable test. The planner now shows exactly what cannot fit. It adjusts estimates from completed work, prepares a daily briefing, and helps students revise using cited passages from their own notes.

Reviewers can explore 30 synthetic days in a browser without installing anything. Add 45 minutes tomorrow from 13:00 to 13:45 to resolve the project shortfall. Reload to reset. The downloadable Python application supports personal study records and runs without an API key.

## How I used Codex

I supplied the study problem and requested a phased workflow. Codex inspected the repository, helped design and implement the planner, wrote regression tests, exercised browser controls and organized changes into branches and pull requests. The evidence pack connects selected prompts to code, tests and observable model settings. Earlier per-turn settings that could not be established are marked unverified.

## Results to cite

The controlled scheduling replay reduced the urgent quiz shortage from 45 minutes to zero with the same 90 available minutes. On synthetic weekly queries the planner's first suggestion matched 44 of 55 days versus 23 for the frequency baseline. When the routine changed, planner hits fell to 28. These are benchmark results, not measured academic gains.

## Submission checklist

- [ ] Confirm individual eligibility, registered account, workshop date and the deadline one month later against the [challenge page](https://www.geeksforgeeks.org/build-with-codex-access-code).
- [ ] Check the exact stage labels and add only verifiable historical model evidence available from the workshop or chat records.
- [x] Merge [release PR #16](https://github.com/vipulsawant033/self_learning_agent/pull/16) and publish the v1.0.0 ZIP and checksum.
- [x] Test the public demo with a fresh browser session and verify the schedule change and sample citations.
- [ ] Check the public repository and extract the release on a clean machine. The published v1.0.0 archive predates the Phase 13 documentation.
- [ ] Upload the reviewed evidence file under 10 MB separately. Keep transcripts out of Git. The [repository evidence](../CODEX_EVIDENCE_PACK.md) summarizes selected work.
- [ ] Check the signed-in [submission form](https://docs.google.com/forms/d/e/1FAIpQLScmhNGybHj5MBDIqfYy_u_bZWBR7xec9_VbiInaSVbRYESVjg/viewform) for additional fields, review final answers and save the submission receipt privately.

This is adaptable copy for the participant. The signed-in form fields and submission deadline have not been verified for this account.
