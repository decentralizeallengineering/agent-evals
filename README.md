# agent-evals

Tests for what coding and office agents produce. Every check is a program with a fixed answer; no model judges.

[![folders](https://github.com/decentralizeallengineering/agent-evals/actions/workflows/folders.yml/badge.svg)](https://github.com/decentralizeallengineering/agent-evals/actions/workflows/folders.yml) ![license](https://img.shields.io/badge/license-Apache--2.0-blue)

| Question | folder |
|---|---|
| Did the agent make the Word, Excel, PowerPoint or PDF file I asked for? | [`officecheck`](officecheck) |
| Does my masker find all personal data? Fake documents with exact ground truth, and a leak score. | [`fakepii-docs`](fakepii-docs) |
| Where do I get benchmark tasks with a proven check? From the fixes in your own git history. | [`taskmine`](taskmine) |
| Would my tool set accept the calls a real agent makes? | [`toolcensus`](toolcensus) |
| Is the text in the web page it built any good? | [`uistrings`](uistrings) |

Each folder installs by itself, for example:

```
pip install "git+https://github.com/decentralizeallengineering/agent-evals#subdirectory=officecheck"
```

License: Apache-2.0.
