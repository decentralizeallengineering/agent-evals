#!/usr/bin/env python3
"""uistrings: extract user-visible UI strings from static HTML and JS and flag copy-style problems.

Usage:
    uistrings.py [ROOT] [--glob PATTERN]... [--exclude DIR]... [--skip FLAG[,FLAG]] > out.tsv

Default globs, relative to ROOT (default "."): **/*.html and **/*.js, skipping node_modules, .git, dist, build,
vendor and any --exclude directory name.

Output: TSV on stdout with columns file, line, string, flag.
Every extracted string is emitted; the flag column is empty when nothing applies.
A string can carry several flags, comma-separated. Summary counts go to stderr.
Exit code 0 always, so it can feed a report; filter the TSV (awk -F'\\t' '$4 != ""') in CI.

Flags:
    banned     filler word (seamless, robust, powerful, comprehensive, cutting-edge, effortless,
               simply, just, "please note")
    emoji      emoji or pictograph codepoint
    bang       '!' anywhere in the string ('bang_end' is the strict end-of-string case)
    bang_end   string ends with '!'
    label_long label (button text, label text, title / aria-label) over 3 words
    msg_long   string over 120 characters
    suspect    text that looks broken: undefined, null, [object, NaN, TODO,
               FIXME, lorem, TBD, unrendered {{ }} or ${ } template residue
"""
import glob
import html.parser
import os
import re
import sys

BANNED_RE = re.compile(
    r"\b(seamless|seamlessly|robust|powerful|comprehensive|cutting-edge|effortless|"
    r"simply|just)\b|\bplease\s+note\b",
    re.IGNORECASE,
)
EMOJI_RE = re.compile(
    "["
    "\U0001F000-\U0001FAFF"  # pictographs, emoticons, transport, symbols
    "☀-➿"          # misc symbols and dingbats (includes checkmarks)
    "⬀-⯿"          # misc symbols and arrows block (stars etc.)
    "⌀-⏿"          # misc technical (hourglass, stopwatch)
    "]"
)
SUSPECT_RE = re.compile(
    r"\bundefined\b|\bnull\b|\[object |\bNaN\b|\bTODO\b|\bFIXME\b|\blorem\b|"
    r"\bTBD\b|\{\{|\}\}|\$\{|\bXXX\b|\bplaceholder text\b",
    re.IGNORECASE,
)

LABEL_TAGS = {"button", "label", "summary"}
LABEL_ATTRS = {"title", "aria-label"}
TEXT_ATTRS = {"placeholder"}
MSG_LEN = 120
LABEL_WORDS = 3

# JS: keys / property names whose string value is a label (short UI text)
JS_LABEL_KEYS = {"label", "title", "cta", "button", "ariaLabel", "tooltip", "btn"}
JS_TEXT_KEYS = {
    "text", "msg", "message", "hint", "placeholder", "desc", "description",
    "error", "caption", "heading", "subtitle", "empty", "body", "detail", "help",
}
JS_PROP_RE = re.compile(
    r"\.(textContent|innerText|title|placeholder)\s*=\s*"
)
JS_SETATTR_RE = re.compile(
    r"setAttribute\(\s*['\"](title|placeholder|aria-label)['\"]\s*,\s*"
)
JS_KEY_RE = re.compile(
    r"\b([A-Za-z_][A-Za-z0-9_]*)\s*:\s*"
)
STR_LIT_RE = re.compile(r"(['\"`])((?:\\.|(?!\1).)*)\1")


def clean(s):
    s = re.sub(r"\s+", " ", s).strip()
    return s


def has_letters(s):
    return len(re.findall(r"[A-Za-zÀ-￿]", s)) >= 2


def word_count(s):
    return len(re.findall(r"[A-Za-z0-9À-￿'’-]+", s))


def flags_for(s, is_label):
    out = []
    if BANNED_RE.search(s):
        out.append("banned")
    if EMOJI_RE.search(s):
        out.append("emoji")
    if "!" in s:
        out.append("bang")
    if s.rstrip().endswith("!"):
        out.append("bang_end")
    if is_label and word_count(s) > LABEL_WORDS:
        out.append("label_long")
    if len(s) > MSG_LEN:
        out.append("msg_long")
    if SUSPECT_RE.search(s):
        out.append("suspect")
    return out


class HTMLExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []  # (line, string, is_label)
        self.stack = []  # open tags
        self.skip_depth = 0  # inside script/style/template

    def _label_depth(self):
        return sum(1 for t in self.stack if t in LABEL_TAGS)

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        if tag in ("script", "style", "template"):
            self.skip_depth += 1
        if tag not in ("br", "img", "input", "meta", "link", "hr", "source", "wbr"):
            self.stack.append(tag)
        ad = dict((k, v or "") for k, v in attrs)
        for a in LABEL_ATTRS:
            if ad.get(a) and has_letters(ad[a]):
                self.items.append((line, clean(ad[a]), True))
        for a in TEXT_ATTRS:
            if ad.get(a) and has_letters(ad[a]):
                self.items.append((line, clean(ad[a]), False))

    def handle_startendtag(self, tag, attrs):
        # self-closing: do not push, but still process attributes
        line = self.getpos()[0]
        ad = dict((k, v or "") for k, v in attrs)
        for a in LABEL_ATTRS:
            if ad.get(a) and has_letters(ad[a]):
                self.items.append((line, clean(ad[a]), True))
        for a in TEXT_ATTRS:
            if ad.get(a) and has_letters(ad[a]):
                self.items.append((line, clean(ad[a]), False))

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template") and self.skip_depth:
            self.skip_depth -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.skip_depth:
            return
        s = clean(data)
        if s and has_letters(s):
            self.items.append((self.getpos()[0], s, self._label_depth() > 0))


def extract_html(text):
    p = HTMLExtractor()
    try:
        p.feed(text)
        p.close()
    except Exception:
        pass
    return p.items


def extract_js(text):
    items = []
    for lineno, line in enumerate(text.splitlines(), 1):
        # assignments to textContent / innerText / title / placeholder
        for m in JS_PROP_RE.finditer(line):
            prop = m.group(1)
            lit = STR_LIT_RE.match(line, m.end())
            if lit and has_letters(lit.group(2)):
                is_label = prop in ("title", "placeholder")
                items.append((lineno, clean(lit.group(2)), is_label))
        # setAttribute('title' | 'placeholder' | 'aria-label', '...')
        for m in JS_SETATTR_RE.finditer(line):
            attr = m.group(1)
            lit = STR_LIT_RE.match(line, m.end())
            if lit and has_letters(lit.group(2)):
                items.append((lineno, clean(lit.group(2)), attr in ("title", "aria-label")))
        # message tables: key: 'string'
        for m in JS_KEY_RE.finditer(line):
            key = m.group(1)
            if key not in JS_LABEL_KEYS and key not in JS_TEXT_KEYS:
                continue
            lit = STR_LIT_RE.match(line, m.end())
            if lit and has_letters(lit.group(2)):
                items.append((lineno, clean(lit.group(2)), key in JS_LABEL_KEYS))
    return items


DEFAULT_GLOBS = ["**/*.html", "**/*.js"]
DEFAULT_EXCLUDES = {"node_modules", ".git", "dist", "build", "vendor"}


def targets(root, patterns=None, excludes=()):
    skip = DEFAULT_EXCLUDES | set(excludes)
    files = []
    for pat in patterns or DEFAULT_GLOBS:
        files += sorted(glob.glob(os.path.join(root, pat), recursive=True))
    seen, out = set(), []
    for f in files:
        parts = set(os.path.relpath(f, root).split(os.sep))
        if f not in seen and os.path.isfile(f) and not (parts & skip):
            seen.add(f)
            out.append(f)
    return out


def main():
    args = sys.argv[1:]
    patterns, excludes, skipflags, rest = [], [], set(), []
    while args:
        a = args.pop(0)
        if a == "--glob" and args:
            patterns.append(args.pop(0))
        elif a == "--exclude" and args:
            excludes.append(args.pop(0))
        elif a == "--skip" and args:
            skipflags |= set(args.pop(0).split(","))
        elif a in ("-h", "--help"):
            print(__doc__)
            return
        else:
            rest.append(a)
    root = os.path.abspath(rest[0] if rest else ".")
    rows = []
    counts = {}
    nfiles = 0
    for path in targets(root, patterns, excludes):
        nfiles += 1
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        ext = os.path.splitext(path)[1]
        items = extract_html(text) if ext == ".html" else extract_js(text)
        rel = os.path.relpath(path, root)
        for line, s, is_label in items:
            fl = [f for f in flags_for(s, is_label) if f not in skipflags]
            for f in fl:
                counts[f] = counts.get(f, 0) + 1
            rows.append((rel, line, s, ",".join(fl)))
    print("file\tline\tstring\tflag")
    for rel, line, s, fl in rows:
        print("%s\t%d\t%s\t%s" % (rel, line, s.replace("\t", " "), fl))
    flagged = sum(1 for r in rows if r[3])
    sys.stderr.write("files_scanned=%d strings=%d flagged_strings=%d\n" % (nfiles, len(rows), flagged))
    for k in sorted(counts):
        sys.stderr.write("count %s=%d\n" % (k, counts[k]))


if __name__ == "__main__":
    main()
