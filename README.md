# uistrings

[![tests](https://github.com/decentralizeallengineering/uistrings/actions/workflows/tests.yml/badge.svg)](https://github.com/decentralizeallengineering/uistrings/actions/workflows/tests.yml) ![license](https://img.shields.io/badge/license-Apache--2.0-blue)

Pull every user-visible string out of static HTML and JS and flag copy problems: filler words, emoji, exclamation marks, long button labels, and broken text such as `undefined` or `{{ name }}`. One file, Python 3 standard library only, no browser.

## Example

    $ python3 -I uistrings.py ./site
    files_scanned=1 strings=3 flagged_strings=2
    count bang=1
    count bang_end=1
    count banned=1
    count label_long=1
    file	line	string	flag
    index.html	1	Dashboard
    index.html	2	Save your changes now	label_long
    index.html	3	A seamless, robust way to sync!	banned,bang,bang_end

Summary counts go to stderr, the TSV (`file`, `line`, `string`, `flag`) to stdout, so it feeds a report or a CI filter such as `awk -F'\t' '$4 != ""'`.

## Install

    curl -O https://raw.githubusercontent.com/decentralizeallengineering/uistrings/main/uistrings.py

## Use

    uistrings.py [ROOT] [--glob PATTERN]... [--exclude DIR]... [--skip FLAG[,FLAG]]

- Default globs: `**/*.html` and `**/*.js` under ROOT. `node_modules`, `.git`, `dist`, `build` and `vendor` are skipped; add more with `--exclude`.
- `--skip bang,bang_end` turns flags off if your style allows them.
- Extracted: element text, `title`, `aria-label` and `placeholder` attributes, `.textContent`/`.innerText`/`.title`/`.placeholder` assignments, `setAttribute` literals and message-table keys such as `label:` or `message:` in JS.

| Flag | Meaning |
|---|---|
| `banned` | seamless, robust, powerful, comprehensive, cutting-edge, effortless, simply, just, "please note" |
| `emoji` | emoji or pictograph codepoint |
| `bang`, `bang_end` | `!` anywhere, or at the end |
| `label_long` | label, button text, title or aria-label over 3 words |
| `msg_long` | over 120 characters |
| `suspect` | undefined, null, `[object`, NaN, TODO, FIXME, lorem, TBD, unrendered `{{ }}` or `${ }` |

## Tests

    python3 -m unittest discover -s tests

## License

Apache-2.0, see `LICENSE` and `NOTICE`.
