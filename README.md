![agent-evals](docs/banner.gif)

# agent-evals

Tests for files and tool calls that agents produce. Every check is a program with a fixed answer; no model judges.

The number in the picture: `officecheck` on the demo Word report from [its page](officecheck): seven of eight checks pass, the page number in the footer is missing.

Python 3.12+. Apache-2.0.

| Question | folder |
|---|---|
| Did the agent make the Word, Excel, PowerPoint or PDF file I asked for? | [`officecheck`](officecheck) |
| Does my masker find all personal data? Fake documents with exact ground truth, and a leak score. | [`fakepii-docs`](fakepii-docs) |
| Where do I get benchmark tasks with a proven check? From the fixes in your own git history. | [`taskmine`](taskmine) |
| Would my tool set accept the calls a real agent makes? | [`toolcensus`](toolcensus) |
| Is the text in the web page it built any good? | [`uistrings`](uistrings) |

Each folder installs by itself, for example:

Ubuntu and Debian refuse `pip install` outside a virtual environment. There, first run `sudo apt install git python3-venv && python3 -m venv .venv && . .venv/bin/activate`.

```
pip install "git+https://github.com/decentralizeallengineering/agent-evals#subdirectory=officecheck"
```

License: Apache-2.0.
