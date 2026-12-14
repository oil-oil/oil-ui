"""Regression tests for browser-free HTML syntax checks."""
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/check_inline_js.py"


@unittest.skipUnless(shutil.which("node"), "Node.js required")
class InlineScriptTests(unittest.TestCase):
    def check(self, *sources):
        with tempfile.TemporaryDirectory() as folder:
            files = []
            for number, html in enumerate(sources):
                path = Path(folder) / f"page {number}.html"
                path.write_text(html, encoding="utf-8")
                files.append(path)
            return subprocess.run([sys.executable, SCRIPT, *files], cwd=folder,
                                  env={**os.environ, "PYTHONIOENCODING": "cp1252"},
                                  capture_output=True, encoding="utf-8", timeout=25)

    def test_valid_blocks_are_never_executed_or_resolved(self):
        result = self.check("""
            <script>throw new Error('must not run')</script>
            <SCRIPT TYPE="module">import a from './missing.js'; await a()</SCRIPT>
            <script type="text/javascript; charset=utf-8">const 值 = 1;</script>
        """)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("3 段", result.stdout)

    def test_reports_all_failures_in_html_coordinates(self):
        result = self.check(
            "<h1>Example</h1>\n<script>\nreturn 1;\n</script>\n<script>const = 2;</script>",
            "<script\n type=module>\nexport const = 3;</script>")
        self.assertEqual(result.returncode, 1)
        for location in ("page 0.html:3:", "page 0.html:5:", "page 1.html:3:"):
            self.assertIn(location + " SyntaxError:", result.stderr)

    def test_ignores_data_external_and_inert_markup(self):
        result = self.check("""
            <!-- <script>const =</script> -->
            <script src="missing.js">const =</script>
            <script type="application/json">{"data":1}</script>
            <script type="importmap">{"imports":{}}</script>
            <template><script>const =</script></template>
            <textarea><script>const =</script></textarea>
        """)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0 段", result.stdout)


if __name__ == "__main__":
    unittest.main()
