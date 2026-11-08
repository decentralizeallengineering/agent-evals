"""Run: python3 -m unittest discover -s tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "uistrings.py"


def run(root, *extra):
    r = subprocess.run([sys.executable, "-I", str(TOOL), str(root), *extra], capture_output=True, text=True, timeout=30)
    rows = [l.split("\t") for l in r.stdout.splitlines()[1:]]
    return r, rows


class UiStrings(unittest.TestCase):
    def test_flags(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.html").write_text('<button title="Go">Save your changes now please</button>\n'
                                         '<p>This is a seamless and robust experience!</p>\n<p>undefined</p>\n')
            Path(d, "node_modules").mkdir()
            Path(d, "node_modules", "x.html").write_text("<p>Ignored text here</p>")
            r, rows = run(d)
            self.assertEqual(r.returncode, 0, r.stderr)
            flags = {row[2]: row[3] for row in rows}
            self.assertIn("banned", flags["This is a seamless and robust experience!"])
            self.assertIn("bang_end", flags["This is a seamless and robust experience!"])
            self.assertIn("suspect", flags["undefined"])
            self.assertFalse(any("Ignored" in row[2] for row in rows))

    def test_skip_and_glob(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "b.html").write_text("<p>Wow, simply great!</p>\n")
            _, rows = run(d, "--skip", "banned,bang,bang_end")
            self.assertTrue(rows and all(row[3] == "" for row in rows))
            _, rows = run(d, "--glob", "*.js")
            self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
