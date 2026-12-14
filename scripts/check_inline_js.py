#!/usr/bin/env python3
"""Check executable inline scripts in local HTML with Node.js, without running page code."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys


class Scripts(HTMLParser):
    # Keep markup in raw-text elements from becoming separate scripts.
    CDATA_CONTENT_ELEMENTS = HTMLParser.CDATA_CONTENT_ELEMENTS + (
        "textarea", "title", "style", "noscript", "iframe", "xmp", "noembed", "noframes",
    )

    def __init__(self):
        super().__init__()
        self.blocks = []
        self.kind = None
        self.templates = 0

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.templates += 1
        if tag != "script" or self.templates:
            return
        attr = dict(attrs)
        if "src" in attr:
            return
        kind = (attr.get("type") or "").split(";", 1)[0].strip().lower()
        if kind in ("", "module") or re.fullmatch(r"(text|application)/(x-)?(java|ecma)script", kind):
            self.kind = kind or "classic"

    def handle_endtag(self, tag):
        if tag == "template":
            self.templates = max(0, self.templates - 1)
        if tag == "script":
            self.kind = None

    def handle_data(self, data):
        if self.kind and data.strip():
            self.blocks.append((self.getpos()[0], self.kind, data))


def check(path):
    parser = Scripts()
    parser.feed(path.read_text(encoding="utf-8-sig"))
    parser.close()
    errors = 0
    for line, kind, source in parser.blocks:
        # --check in CommonJS mode accepts top-level return; use browser script grammar instead.
        args = (["--input-type=module", "--check"] if kind == "module" else
                ["-e", "new (require('node:vm').Script)(require('node:fs').readFileSync(0,'utf8'))"])
        result = subprocess.run(["node", *args], input=source, encoding="utf-8",
                                capture_output=True, timeout=15)
        if result.returncode:
            errors += 1
            location = re.search(r"^(?:evalmachine\.<anonymous>|\[stdin\]):(\d+)", result.stderr, re.M)
            pos = line + int(location[1]) - 1 if location else line
            message = next((s for s in result.stderr.splitlines() if s.startswith("SyntaxError:")),
                           result.stderr.strip()[:200])
            print(f"{path}:{pos}: {message}", file=sys.stderr)
    print(f"{path}: {len(parser.blocks)} 段内联脚本，{errors} 处检查失败，未执行页面。")
    return errors


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files", nargs="+", type=Path)
    errors = 0
    for path in cli.parse_args().files:
        try:
            errors += check(path)
        except (OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
            print(f"{path}: 无法检查：{exc}", file=sys.stderr)
            errors += 1
    return int(errors != 0)


if __name__ == "__main__":
    # Keep redirected diagnostics readable on Windows legacy code pages.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
