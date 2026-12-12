"""Tests for scripts/measure_reference.py using only Python standard library."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/measure_reference.py"
sys.path.insert(0, str(ROOT / "scripts"))
import measure_reference  # noqa: E402


def make_test_png(path: Path) -> None:
    pixels: list[tuple[int, int, int, int]] = []
    for y in range(60):
        for x in range(80):
            if 10 <= x < 30 and 10 <= y < 30:
                pixels.append((48, 60, 53, 255))  # #303C35 forest ink
            elif 40 <= x < 70 and 15 <= y < 45:
                if 50 <= x < 60 and 25 <= y < 35:
                    pixels.append((210, 120, 60, 255))  # foreground warm ochre
                else:
                    pixels.append((0, 255, 0, 255))  # chroma green background
            else:
                pixels.append((250, 248, 241, 255))  # #FAF8F1 warm paper
    img = measure_reference.SimpleRGBAImage(80, 60, pixels)
    path.write_bytes(img.to_png_bytes())


class MeasureReferenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="oil-measure-test-")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.png_path = self.folder / "ref.png"
        make_test_png(self.png_path)

    def test_cli_direct_color_box_and_extract_with_chroma_key(self) -> None:
        out_dir = self.folder / "direct-out"
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                str(self.png_path),
                "--color",
                "paper=0,0,8,8",
                "--color",
                "ink=12,12,12,12",
                "--box",
                "card=10,10,20,20",
                "--extract",
                "badge=40,15,30,30",
                "--key-color",
                "#00FF00",
                "--despill",
                "--css-width",
                "160",
                "--out-dir",
                str(out_dir),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        data = json.loads(proc.stdout)
        by_name = {r["name"]: r for r in data["regions"]}
        self.assertEqual(by_name["paper"]["color"]["median_hex"], "#FAF8F1")
        self.assertEqual(by_name["ink"]["color"]["median_hex"], "#303C35")
        self.assertEqual(by_name["card"]["css_box"], [20.0, 20.0, 40.0, 40.0])
        extracted = out_dir / "badge.png"
        self.assertTrue(extracted.is_file())
        badge_img = measure_reference.SimpleRGBAImage.open_bytes(extracted.read_bytes())
        self.assertEqual(badge_img.size, (30, 30))
        self.assertEqual(badge_img.getpixel((0, 0))[3], 0)
        self.assertEqual(badge_img.getpixel((15, 15))[:3], (210, 120, 60))
        self.assertEqual(badge_img.getpixel((15, 15))[3], 255)

    def test_manifest_mode_writes_measurements_and_annotations_svg(self) -> None:
        manifest = self.folder / "manifest.json"
        out_dir = self.folder / "measured"
        manifest.write_text(
            json.dumps(
                {
                    "reference": "ref.png",
                    "css_viewport_width": 160,
                    "regions": [
                        {"name": "bg", "kind": "color", "box": [0, 0, 8, 8]},
                        {"name": "col_a", "kind": "box", "box": [10, 10, 20, 20], "group": "cols"},
                        {"name": "col_b", "kind": "box", "box": [40, 10, 20, 20], "group": "cols"},
                    ],
                }
            ),
            encoding="utf-8",
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--manifest", str(manifest), "--out-dir", str(out_dir)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        summary = json.loads(proc.stdout)
        self.assertEqual(summary["regions"], 3)
        self.assertEqual(summary["groups"], 1)
        self.assertTrue((out_dir / "measurements.json").is_file())
        self.assertTrue((out_dir / "annotations.svg").is_file())

    def test_pure_stdlib_rgba_fallback_matches_measurements(self) -> None:
        im = measure_reference.SimpleRGBAImage.open_bytes(self.png_path.read_bytes())
        self.assertEqual(im.size, (80, 60))
        self.assertEqual(im.getpixel((15, 15)), (48, 60, 53, 255))


def make_filtered_png(path: Path, ftype: int) -> None:
    """8-bit RGB PNG whose every scanline uses the given filter type (for Paeth etc.)."""
    import struct, zlib
    w, h = 80, 60
    raw_rows = []
    for y in range(h):
        row = bytearray()
        for x in range(w):
            row.extend((x % 256, y % 256, (x + y) % 256))
        raw_rows.append(bytes(row))
    def paeth(a, b, c):
        p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
    filtered = bytearray(); prev = bytes(w * 3)
    for cur in raw_rows:
        filtered.append(ftype)
        for i, v in enumerate(cur):
            a = cur[i - 3] if i >= 3 else 0; b = prev[i]; c = prev[i - 3] if i >= 3 else 0
            pred = {0: 0, 1: a, 2: b, 3: (a + b) // 2, 4: paeth(a, b, c)}[ftype]
            filtered.append((v - pred) & 0xFF)
        prev = cur
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(filtered))) + chunk(b"IEND", b""))


class NoPillowFastPathTests(unittest.TestCase):
    """python3 -S 强制无 Pillow 时：纯量框不建全图像素、局部取色只还原到采样下沿。"""
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="oil-measure-fast-")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.png_path = self.folder / "ref.png"
        make_test_png(self.png_path)

    def run_s(self, *args):
        return subprocess.run([sys.executable, "-S", str(SCRIPT), *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")

    def test_pure_box_no_pixel_build(self):
        proc = self.run_s(str(self.png_path), "--box", "card=10,10,20,20")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["source_size"], [80, 60])
        self.assertEqual(data["regions"][0]["name"], "card")

    def test_top_color_and_bottom_color_match_full(self):
        for spec, expect in [("paper=0,0,8,8", "#FAF8F1"), ("ink=12,12,12,12", "#303C35")]:
            proc = self.run_s(str(self.png_path), "--color", spec)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["regions"][0]["color"]["median_hex"], expect)
        # bottom color (deepest row) still correct via fast path
        proc = self.run_s(str(self.png_path), "--color", "bottom=0,52,80,8")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["regions"][0]["color"]["median_hex"], "#FAF8F1")

    def test_all_filter_types(self):
        for ftype in range(5):
            with self.subTest(filter=ftype):
                path = self.folder / f"f{ftype}.png"
                make_filtered_png(path, ftype)
                im = measure_reference.SimpleRGBAImage.open_bytes(path.read_bytes(), rows=10)
                self.assertEqual(im.size, (80, 60))
                self.assertEqual(im.getpixel((5, 5))[:3], (5, 5, 10))
                proc = self.run_s(str(path), "--color", "top=0,0,10,10")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                got = json.loads(proc.stdout)["regions"][0]["color"]["median_hex"]
                # 与完整解码（out 目录走非快路径）的真实输出严格比对
                full = self.run_s(str(path), "--color", "top=0,0,10,10", "--out-dir", str(self.folder / f"full-{ftype}"))
                self.assertEqual(full.returncode, 0, full.stderr)
                want = json.loads(full.stdout)["regions"][0]["color"]["median_hex"]
                self.assertEqual(got, want)

    def test_truncated_and_bad_filter_rejected(self):
        data = self.png_path.read_bytes()
        bad = self.folder / "bad.png"; bad.write_bytes(data[: max(10, len(data) // 2)])
        proc = self.run_s(str(bad), "--box", "b=0,0,10,10")
        self.assertNotEqual(proc.returncode, 0)
        # corrupt a filter byte: decompress, set first row filter=9, recompress
        import struct, zlib
        # rebuild via filtered png then patch
        good = self.folder / "good.png"; make_filtered_png(good, 0)
        g = good.read_bytes()
        # find IDAT payload, decompress, set filter byte 9, recompress, rewrite
        pos = 8; idat = b""; chunks = []
        while pos < len(g):
            ln = struct.unpack(">I", g[pos:pos+4])[0]; typ = g[pos+4:pos+8]; payload = g[pos+8:pos+8+ln]
            chunks.append((typ, payload)); pos += 12 + ln
            if typ == b"IDAT": idat += payload
        raw = bytearray(zlib.decompress(idat)); raw[0] = 9
        def chunk(kind, payload):
            return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        rebuilt = b"\x89PNG\r\n\x1a\n" + b"".join(chunk(t, zlib.compress(bytes(raw)) if t == b"IDAT" else pl) for t, pl in chunks if t != b"IEND") + chunk(b"IEND", b"")
        bad2 = self.folder / "bad2.png"; bad2.write_bytes(rebuilt)
        proc2 = self.run_s(str(bad2), "--box", "b=0,0,10,10")
        self.assertNotEqual(proc2.returncode, 0, proc2.stdout)
    def test_malformed_regions_rejected_with_value_error(self):
        cases = [
            {"reference": str(self.png_path), "regions": "not-a-list"},
            {"reference": str(self.png_path), "regions": [{"kind": "color"}]},
            {"reference": str(self.png_path), "regions": [{"name": "x", "kind": "color", "box": [0, 0]}]},
            {"reference": str(self.png_path), "regions": [{"name": "x", "kind": "color", "box": [-1, 0, 5, 5]}]},
            {"reference": str(self.png_path), "regions": [{"name": "x", "kind": "color", "box": [0, 0, 5.5, 5]}]},
        ]
        for idx, data in enumerate(cases):
            with self.subTest(case=idx):
                manifest = self.folder / f"bad-{idx}.json"
                manifest.write_text(json.dumps(data), encoding="utf-8")
                proc = subprocess.run([sys.executable, "-S", str(SCRIPT), "--manifest", str(manifest), "--out-dir", str(self.folder / f"badout-{idx}")],
                                      cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn("测量失败", proc.stderr + proc.stdout)
                self.assertNotIn("KeyError", proc.stderr)
                self.assertNotIn("AttributeError", proc.stderr)


if __name__ == "__main__":
    unittest.main()
