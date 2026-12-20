# Competition submission draft

**Project name** — Self-Learning Study Planner

**One-line pitch** — A local study assistant that protects urgent deadlines, learns from actual study sessions and prepares tomorrow's likely questions.

## Project description

While working full time and pursuing a master's in AI, I had a recurring decision to make. With 90 minutes left after work, should I start a large assignment or prepare for a quiz due tomorrow?

My first planner gave the assignment all 90 minutes. I used Codex to reproduce that mistake, protect the earlier deadline and turn the scenario into a repeatable test. The planner now shows exactly what cannot fit. It adjusts estimates from completed work, prepares a daily briefing, and helps students revise using cited passages from their own notes.

Reviewers can explore 30 synthetic days with one command. The demo keeps personal records separate and runs without an API key.

## How I used Codex

I supplied the study problem and requested a phased workflow. Codex inspected the repository, helped design and implement the planner, wrote regression tests, exercised browser controls and organized changes into branches and pull requests. The evidence pack connects selected prompts to code, tests and observable model settings. Earlier per-turn settings that could not be established are marked unverified.

## Results to cite

The controlled scheduling replay reduced the urgent quiz shortage from 45 minutes to zero with the same 90 available minutes. On synthetic weekly queries the planner's first suggestion matched 44 of 55 days versus 23 for the frequency baseline. When the routine changed, planner hits fell to 28. These are benchmark results, not measured academic gains.

## Submission checklist

- [ ] Confirm individual eligibility, registered account, workshop date and the deadline one month later against the [challenge page](https://www.geeksforgeeks.org/build-with-codex-access-code).
- [ ] Check the exact stage labels and add only verifiable historical model evidence available from the workshop or chat records.
- [ ] Merge the reviewed release branch after CI passes. Confirm [the public repository](https://github.com/vipulsawant033/self_learning_agent) shows AGENTS.md and commit history while signed out.
- [ ] Build from the final approved revision using `python build_release.py`. Verify the printed revision, tag the same commit and publish the ZIP and checksum with the [release notes](../RELEASE_NOTES.md).
- [ ] Copy the actual public release URL from [GitHub Releases](https://github.com/vipulsawant033/self_learning_agent/releases). Test download and extraction while signed out. A loopback address cannot serve as a public submission link.
- [ ] Copy the public permalink to [CODEX_EVIDENCE_PACK.md](../CODEX_EVIDENCE_PACK.md) at that revision. Use the [two-minute script](demo-script.md) for a recording if needed.
- [ ] Check the signed-in [submission form](https://docs.google.com/forms/d/e/1FAIpQLScmhNGybHj5MBDIqfYy_u_bZWBR7xec9_VbiInaSVbRYESVjg/viewform) for additional fields, review final answers and save the submission receipt privately.

This is adaptable copy for the participant. The signed-in form fields and submission deadline have not been verified for this account.
