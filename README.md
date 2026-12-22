![agent-evals](docs/banner.webp)

# agent-evals

**Tests for what agents produce.** Every check is a program with a fixed answer. No model judges.

[![tests](https://img.shields.io/github/actions/workflow/status/decentralizeallengineering/agent-evals/folders.yml?label=tests&labelColor=000000)](https://github.com/decentralizeallengineering/agent-evals/actions) [![release](https://img.shields.io/github/v/release/decentralizeallengineering/agent-evals?color=f0dfae&labelColor=000000)](https://github.com/decentralizeallengineering/agent-evals/releases) [![python](https://img.shields.io/badge/python-3.12%2B-f0dfae?labelColor=000000)](https://github.com/decentralizeallengineering/agent-evals#readme) [![license](https://img.shields.io/badge/license-Apache--2.0-f0dfae?labelColor=000000)](LICENSE)

![A Word report graded by eight checks: seven pass, the missing page number is found](docs/result.png)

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
