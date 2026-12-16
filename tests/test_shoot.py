"""Exercise the zero-dependency screenshot CLI against a real local browser."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "shoot.mjs"
NODE = shutil.which("node")

HANDOFF_WATCHDOG = """import {appendFileSync} from 'node:fs';
const native=globalThis.setTimeout;let fired=false;
globalThis.setTimeout=(cb,ms,...args)=>{
 if(!fired&&(ms===10000||ms===20000)&&new Error().stack.includes("chrome.mjs")&&String(cb).includes("浏览器提前退出")){
   fired=true;appendFileSync(process.env.SHOOT_TEST_WATCHLOG,JSON.stringify([process.pid,ms])+String.fromCharCode(10));
   return native(cb,1500,...args);
 }
 return native(cb,ms,...args);
}
"""


def find_browser():
    candidates = [os.environ.get("CHROME_PATH")]
    if sys.platform == "darwin":
        candidates += [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ]
    elif sys.platform == "win32":
        for variable in ("PROGRAMFILES", "PROGRAMFILES(X86)"):
            root = os.environ.get(variable)
            if root:
                candidates += [
                    str(Path(root) / "Google/Chrome/Application/chrome.exe"),
                    str(Path(root) / "Microsoft/Edge/Application/msedge.exe"),
                ]
    candidates += [shutil.which(name) for name in (
        "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge",
    )]
    return next((path for path in candidates if path and Path(path).is_file()), None)


def write_solid_png(path, width, height, rgb):
    import struct
    import zlib

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress((b'\0' + bytes(rgb) * width) * height)) + chunk(b'IEND', b''))


@unittest.skipUnless(NODE, "Node is not installed")
class ShootCLITests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed to inspect encoded frames')
    def test_encoder_keeps_short_feedback_at_its_original_time(self):
        with tempfile.TemporaryDirectory(prefix='oil-shoot-encoding-') as temp:
            folder = Path(temp)
            for name, color in [('red', (255, 0, 0)), ('blue', (0, 0, 255)), ('green', (0, 255, 0))]:
                ppm = b'P6\n64 64\n255\n' + bytes(color) * (64 * 64)
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-i', '-',
                                '-frames:v', '1', str(folder / (name + '.jpg'))],
                               input=ppm, check=True, capture_output=True, timeout=10)
            # Exercise the production concat writer without timing a real browser animation.
            javascript = '''import {readFileSync} from 'node:fs'; import {basename} from 'node:path';
const source=readFileSync(process.argv[1],'utf8');
const writer=source.slice(source.indexOf('function screencastList('),source.indexOf('async function record('));
const frames=JSON.parse(process.argv[2]);const finished=Number(process.argv[3]);
process.stdout.write(eval(writer+'; screencastList(frames,finished)'));'''
            frames = [{'name': name + '.jpg', 't': t} for name, t in
                      [('red', 0), ('blue', .949), ('green', .965), ('blue', 2.13)]]
            result = subprocess.run([NODE, '--input-type=module', '-e', javascript, str(SCRIPT), json.dumps(frames), '2.146'],
                                    check=True, capture_output=True, text=True, timeout=10, encoding='utf-8')
            (folder / 'list.txt').write_text(result.stdout, encoding='utf-8')
            video = folder / 'record.mp4'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i',
                            str(folder / 'list.txt'), '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=30',
                            '-pix_fmt', 'yuv420p', str(video)], check=True, capture_output=True, timeout=10)
            decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf',
                                      'format=rgb24,crop=1:1:32:32', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                                     check=True, capture_output=True, timeout=10).stdout
            # The 949ms blue feedback overlaps the 30fps sample at frame 28; default JPEG
            # time-base rounding used to erase it while the separately saved JPEG survived.
            red, green, blue = decoded[28 * 3:29 * 3]
            self.assertLess(red, 50)
            self.assertLess(green, 50)
            self.assertGreater(blue, 180)
            # The end screenshot must also survive an ending halfway between output ticks.
            tail_frames = [{'name': 'red.jpg', 't': 0}, {'name': 'blue.jpg', 't': .950}]
            result = subprocess.run([NODE, '--input-type=module', '-e', javascript, str(SCRIPT),
                                     json.dumps(tail_frames), '.950'], check=True, capture_output=True, text=True, timeout=10, encoding='utf-8')
            (folder / 'list.txt').write_text(result.stdout, encoding='utf-8')
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i',
                            str(folder / 'list.txt'), '-vf', 'fps=30', '-pix_fmt', 'yuv420p', str(video)],
                           check=True, capture_output=True, timeout=10)
            decoded = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(video), '-vf',
                                      'format=rgb24,crop=1:1:32:32', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                                     check=True, capture_output=True, timeout=10).stdout
            self.assertGreater(decoded[-1], 180, 'The appended screenshot must be the encoded last frame')
            self.assertLess(len(decoded) / (3 * 30), 3, 'A sub-second recording must not be padded to three seconds')

    def test_audit_flag(self):
        self.assertIn("audit", self.dry("--audit")["flags"])
        self.assertNotIn("audit", self.dry()["flags"])

    def test_help(self):
        result = subprocess.run([NODE, str(SCRIPT), "--help"], cwd=ROOT,
                                capture_output=True, text=True, timeout=10, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("用法", result.stdout)

    def test_timeout_scale_validation(self):
        plan = self.dry('--timeout-scale', '2')
        self.assertEqual(plan['options']['timeout-scale'], '2')
        for value in ('0', '-1', '0.5', 'NaN', 'Infinity', 'slow'):
            with self.subTest(value=value):
                message = self.dry('--timeout-scale', value, ok=False)
                self.assertIn('收到 ' + value, message)
                self.assertIn('--timeout-scale 2', message)

    def test_missing_target(self):
        result = subprocess.run([NODE, str(SCRIPT)], cwd=ROOT,
                                capture_output=True, text=True, timeout=10, encoding='utf-8')
        self.assertNotEqual(result.returncode, 0)

    def test_unknown_option(self):
        for args in (("--xxx",), ("--xxx", "value")):
            with self.subTest(args=args):
                result = subprocess.run([NODE, str(SCRIPT), *args], cwd=ROOT,
                                        capture_output=True, text=True, timeout=10, encoding='utf-8')
                self.assertEqual(result.returncode, 1)
                self.assertIn("不认识的选项 --xxx", result.stderr)
                self.assertIn("是不是想写", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_missing_option_value(self):
        for option in ("--out", "--size", "--states", "--param", "--zoom", "--steps", "--hold", "--wait", "--compare", "--timeout-scale", "--selector"):
            for following in ((), ("--force",)):
                with self.subTest(option=option, following=following):
                    result = subprocess.run([NODE, str(SCRIPT), option, *following], cwd=ROOT,
                                            capture_output=True, text=True, timeout=10, encoding='utf-8')
                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(result.stderr, f"shoot：{option} 需要一个值\n")

    def dry(self, *args, ok=True):
        result = subprocess.run([NODE, str(SCRIPT), "page.html", "--dry-run", *args],
                                cwd=ROOT, capture_output=True, text=True, timeout=10, encoding='utf-8')
        self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
        return json.loads(result.stdout) if ok else result.stderr

    def test_selector_parsing_and_incompatible_modes(self):
        for raw, expected in [('.card', {'kind': 'css', 'value': '.card'}),
                              ('text="Save"', {'kind': 'text', 'value': 'Save'}),
                              ('button:has-text("Save")', {'kind': 'has-text', 'css': 'button', 'value': 'Save'})]:
            with self.subTest(selector=raw):
                self.assertEqual(self.dry('--selector', raw)['selector'], expected)
        self.assertEqual(self.dry('--selector=.card', '--thumb')['selector']['value'], '.card')
        for flag in ('--full', '--record', '--motion', '--entry', '--evidence'):
            with self.subTest(flag=flag):
                message = self.dry('--selector', '.card', flag, ok=False)
                self.assertIn('--selector', message)
                self.assertIn(flag, message)
        self.assertIn('缺少选择器', self.dry('--selector', '   ', ok=False))

    def test_multiple_targets_dry_run(self):
        for args in [('a.html', 'b.html', 'c.html'), ('a.html,b.html,c.html',)]:
            result = subprocess.run([NODE, str(SCRIPT), *args, '--dry-run'], cwd=ROOT,
                                    capture_output=True, text=True, timeout=10, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            plan = json.loads(result.stdout)
            self.assertEqual(plan['target'], 'a.html')
            self.assertEqual(plan['targets'], ['a.html', 'b.html', 'c.html'])
        self.assertNotIn('targets', self.dry())
        self.assertIn('no-sheet', self.dry('other.html', '--no-sheet')['flags'])

    def test_explorer_directory_and_manifest_dry_run(self):
        with tempfile.TemporaryDirectory(prefix='oil-explore-cli-') as temp:
            folder = Path(temp)
            def plan(target, ok=True):
                result = subprocess.run([NODE, str(SCRIPT), str(target), '--dry-run'], cwd=ROOT,
                                        capture_output=True, text=True, timeout=10, encoding='utf-8')
                self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
                return json.loads(result.stdout) if ok else result.stderr
            self.assertIn('找不到候选 HTML', plan(folder, ok=False))
            for name in ('b.html', 'a.html', 'style-explorer.html'):
                (folder / name).write_text('<div>Candidate</div>', encoding='utf-8')
            expected = [str(folder / name) for name in ('a.html', 'b.html')]
            self.assertEqual(plan(folder)['targets'], expected)
            (folder / 'index.html').write_text('<div>Index</div>', encoding='utf-8')
            self.assertEqual(plan(folder)['target'], str(folder))
            self.assertNotIn('targets', plan(folder))
            manifest = folder / 'manifest.json'
            manifest.write_text(json.dumps({'candidates': [
                {'kind': 'html', 'source': 'b.html', 'id': 'beta', 'name': '方向乙'},
                {'source': 'a.html', 'id': 'alpha', 'name': '方向甲'},
                {'kind': 'image', 'source': 'sample.png'},
                {'kind': 'html', 'source': 'https://example.test/page.html'},
            ]}), encoding='utf-8')
            for target in (folder, manifest):
                parsed = plan(target)
                self.assertEqual(parsed['target'], expected[1])
                self.assertEqual(parsed['targets'], list(reversed(expected)))
            manifest.write_text('{bad json', encoding='utf-8')
            self.assertIn('无法读取 manifest', plan(folder, ok=False))

    def test_dry_run_corpus_regressions(self):
        # Twenty corpus patterns; project-specific classes, labels and text are neutralized.
        cases = [
            ('click "[data-thread=sample]"', "click", "[data-thread=sample]"),
            ('click [data-id="sample"]', "click", '[data-id="sample"]'),
            ('click \'.cause [data-latest-release]\'', "click", '.cause [data-latest-release]'),
            ('click .nav button[data-view=sample]', "click", '.nav button[data-view=sample]'),
            ('click [aria-label="Send money"]', "click", '[aria-label="Send money"]'),
            ('click "[aria-label=\\"Send money\\"]"', "click", '[aria-label="Send money"]'),
            ('click \'[aria-label="Start Sample task"]\'', "click", '[aria-label="Start Sample task"]'),
            ('click ".nav button:nth-child(3)"', "click", '.nav button:nth-child(3)'),
            ('hover "[data-message=sample] .reaction"', "hover", '[data-message=sample] .reaction'),
            ('drag "[data-tile=\\"1\\"] .tile-paper" 240 0', "drag", '[data-tile="1"] .tile-paper'),
            ('drag [data-id="sample"] 214 -350', "drag", '[data-id="sample"]'),
            ('drag ".sample-line:nth-child(2)" 45 0', "drag", '.sample-line:nth-child(2)'),
            ('type #message-input 示例内容', "type", '#message-input'),
            ('type [aria-label="Message box"] 你好', "type", '[aria-label="Message box"]'),
            ('type "#search" Sample', "type", '#search'),
            ('click text=More', "click", 'More'),
            ('click button:has-text("Undo")', "click", 'Undo'),
            ('wait450', "wait", None),
            ('key ControlOrMeta+A', "key", None),
            ('key Meta+r', "key", None),
        ]
        for raw, action, selector in cases:
            with self.subTest(raw=raw):
                step = self.dry("--steps", raw)["groups"][0]["steps"][0]
                self.assertEqual(step["action"], action)
                if selector is not None:
                    self.assertEqual(step["selector"]["value"], selector)

    def test_dry_run_balanced_steps_and_parameters(self):
        parsed = self.dry("--steps", 'open: click [data-label="a;b"]; click :is([data-label="a;b"]); '
                          'type ".form input" "hello; world"; select #choice "Second item"; '
                          'wait450; wait 450ms; wait 0.5s; key Shift+Tab',
                          "--steps", 'click :has-text(\'Undo; action\')', "--mark", '1=text="a;b"')
        steps = parsed["groups"][0]["steps"]
        self.assertEqual(parsed["groups"][0]["name"], "open")
        self.assertEqual(len(steps), 8)
        self.assertEqual(steps[2]["params"], {"text": "hello; world"})
        self.assertEqual(steps[3]["params"], {"value": "Second item"})
        self.assertEqual([s["params"]["ms"] for s in steps[4:7]], [450, 450, 500])
        self.assertEqual(parsed["groups"][1]["name"], None)
        self.assertEqual(parsed["marks"][0]["selector"]["kind"], "text")
        for raw, expected in [('type #input "text [without a closing bracket"', 'text [without a closing bracket'),
                              ("type #input don't stop", "don't stop"),
                              ('type "body [aria-label="Message box"]" "hello world"', 'hello world')]:
            self.assertEqual(self.dry("--steps", raw)["groups"][0]["steps"][0]["params"]["text"], expected)
        for raw, action in [('doubleclick .a', 'dblclick'), ('press Control+A', 'key'),
                            ('fill #input "hello"', 'fill'), ('sleep 0.5s', 'wait'), ('waitfor text=Ready', 'waitfor')]:
            self.assertEqual(self.dry("--steps=" + raw)["groups"][0]["steps"][0]["action"], action)

    def test_fill_parses_as_replacement_action(self):
        for raw, kind, value, text in [
            ('fill ".form input" "hello world"', 'css', '.form input', 'hello world'),
            ('fill [aria-label="Message box"] ""', 'css', '[aria-label="Message box"]', ''),
            ('fill text="Old message" new', 'text', 'Old message', 'new'),
            ("fill textarea:has-text('Old message') new", 'has-text', 'Old message', 'new'),
        ]:
            with self.subTest(raw=raw):
                step = self.dry('--steps', raw)['groups'][0]['steps'][0]
                self.assertEqual(step['action'], 'fill')
                self.assertEqual(step['selector']['kind'], kind)
                self.assertEqual(step['selector']['value'], value)
                self.assertEqual(step['params'], {'text': text})
        self.assertIn('例如 fill #field "hello world"', self.dry('--steps', 'fill #field', ok=False))

    def test_dry_run_does_not_launch_or_write_and_shares_errors(self):
        with tempfile.TemporaryDirectory(prefix="oil-shoot-dry-") as folder:
            output = Path(folder) / "never-created"
            env = dict(os.environ, CHROME_PATH=str(Path(folder) / "no-browser"))
            args = [NODE, str(SCRIPT), "missing-page.html", "--out", str(output)]
            result = subprocess.run([*args, "--dry-run", "--steps", "click .nav button"],
                                    cwd=ROOT, env=env, capture_output=True, text=True, timeout=10, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["groups"][0]["steps"][0]["selector"]["kind"], "css")
            self.assertFalse(output.exists())
            errors = []
            for extra in ([], ["--dry-run"]):
                result = subprocess.run([*args, *extra, "--steps", "drag .tile 20 nope"],
                                        cwd=ROOT, env=env, capture_output=True, text=True, timeout=10, encoding='utf-8')
                self.assertEqual(result.returncode, 1)
                errors.append(result.stderr)
            self.assertEqual(errors[0], errors[1])

    def test_option_forms_aliases_and_errors(self):
        parsed = self.dry("--size=desktop,phone,mobile,800x600", "--zoom", "1,2", "--query=a=1&b=2", "--states", "idle,done")
        self.assertEqual(parsed["sizes"], [{"w": 1440, "h": 900}, {"w": 390, "h": 844}, {"w": 800, "h": 600}])
        self.assertEqual(parsed["zooms"], [1, 2])
        self.assertEqual(self.dry("--size", "mobile")["sizes"], [{"w": 390, "h": 844}])
        self.assertTrue(any("尺寸 已去重" in n for n in parsed["notices"]))
        self.assertEqual(self.dry()["sizes"], [{"w": 390, "h": 844}])
        self.assertEqual(self.dry("--thumb")["options"]["wait"], "150")
        self.assertIn("--thumb 只用于快速缩略图", self.dry("--thumb", "--full", ok=False))
        for flag in ("--full", "--thumb", "--mask", "--sheet", "--record", "--motion", "--entry", "--evidence"):
            with self.subTest(flag=flag):
                error = self.dry(flag, "extra", ok=False)
                self.assertIn("page.html 和 extra", error)
                self.assertIn(flag + " 不带参数", error)
        for args, expected in [
            (("--zoon", "2"), "--zoom"),
            (("--motion", ".respond"), '--motion 不带参数'),
            (("--full", "extra"), "page.html 和 extra"),
            (("--record=true",), "不带参数"), (("--zoom=0",), "--zoom 1,2"),
            (("--size=0x900",), "--size desktop"), (("--wait=abc",), "--wait 1000"),
            (("--steps", "clik .open"), "是不是想写 click"),
            (("--steps", "drag .a 1 nope"), "drag .tiles .paper 240 0"),
            (("--steps", "wait nope"), "wait 450ms"),
            (("--steps", "click [aria-label=\"x]"), "没有配对"),
            (("--steps", "key Invalid+A"), "ControlOrMeta+A"),
            (("--steps", "same: click .a", "--steps", "same: click .b"), "名字重复"),
        ]:
            with self.subTest(args=args):
                error = self.dry(*args, ok=False)
                self.assertIn(expected, error)

    def test_action_names_are_valid_group_names(self):
        for name, body in [('scroll', 'scroll 950; wait 300'), ('hover', 'hover .x'),
                           ('click', 'click .x'), ('sleep', 'wait 0')]:
            group = self.dry('--steps', name + ': ' + body)['groups'][0]
            self.assertEqual(group['name'], name)
            self.assertEqual(group['id'], name)
            self.assertEqual(group['steps'][0]['raw'], body.split(';')[0])

    def test_glued_numbers_only_apply_to_numeric_options(self):
        compact = self.dry('--hold1000', '--wait450', '--zoom1,2', '--timeout-scale2',
                           '--steps', 'wait450; wait0.5s; sleep450')
        spaced = self.dry('--hold', '1000', '--wait', '450', '--zoom', '1,2', '--timeout-scale', '2',
                          '--steps', 'wait450; wait0.5s; sleep450')
        self.assertEqual(compact, spaced)
        self.assertEqual([step['params']['ms'] for step in compact['groups'][0]['steps']], [450, 500, 450])
        for arg in ['--out123', '--size390x844', '--states123', '--full1000', '--steps450']:
            self.assertIn('不认识的选项', self.dry(arg, ok=False))
        for arg in ['--hold1000ms', '--wait450ms', '--zoom0', '--timeout-scale0.5']:
            self.assertIn('收到', self.dry(arg, ok=False))

    def test_stitch_and_sequence_options_validate_without_launching(self):
        with tempfile.TemporaryDirectory(prefix='oil-shoot-stitch-cli-') as temp:
            image = Path(temp) / 'before image.png'
            image.write_bytes(b'checked by the browser only when rendering')
            output = Path(temp) / 'not-created'

            def run(*args, ok=False):
                result = subprocess.run([NODE, str(SCRIPT), *args, '--dry-run', '--out', str(output)],
                                        cwd=ROOT, capture_output=True, text=True, timeout=10, encoding='utf-8')
                self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
                self.assertFalse(output.exists())
                return json.loads(result.stdout) if ok else result.stderr

            plan = run('--stitch', str(image), '--label', '修改前', '--stitch=' + str(image),
                       '--label=修改后', '--columns2', ok=True)
            self.assertNotIn('target', plan)
            self.assertEqual(plan['stitch'], [{'path': str(image), 'label': '修改前'}, {'path': str(image), 'label': '修改后'}])
            self.assertEqual(plan['options']['columns'], '2')
            for args, hint in [
                (['--stitch'], '--stitch before.png'),
                (['--label', '修改前'], '--stitch before.png --label "修改前"'),
                (['--stitch', str(image), '--label', '前', '--label', '后'], '--label'),
                (['--stitch', str(Path(temp) / 'missing.png')], '第 1 张图片'),
                (['--stitch', temp], '不是文件'),
                (['page.html', '--stitch', str(image)], '拼图不需要页面'),
                (['--stitch', str(image), str(image), str(image)], '每张图片前都要写 --stitch'),
                (['--stitch', str(image), '--record'], '拼图不需要页面'),
                (['--stitch', str(image), '--frames', '8'], '拼图不需要页面'),
                (['--frames', '8'], '缺少页面'),
                (['page.html', '--record', '--frames'], '--record --frames 8'),
                (['page.html', '--columns', '2'], '--record --frames 8 --columns 4'),
                (['--stitch', str(image), '--columns', '0'], '--columns 2'),
                (['--stitch', str(image), '--columns', '2.5'], '--columns 2'),
            ]:
                with self.subTest(args=args):
                    message = run(*args)
                    self.assertIn(hint, message)
                    self.assertIn('收到', message)
                    self.assertIn('例如', message)
            for value in ['0', '1', '-1', '2.5', 'NaN', '121', '99999999999999999']:
                self.assertIn('收到 ' + value, run('page.html', '--record', '--frames', value))
            plan = run('page.html', '--record', '--frames8', '--columns4', ok=True)
            self.assertEqual(plan['options']['frames'], '8')
            self.assertEqual(plan['options']['columns'], '4')
            self.assertEqual(self.dry('--evidence', '--frames', '6')['options']['frames'], '6')
            self.assertEqual(self.dry('--frames8')['options']['frames'], '8')
            self.assertIn('--frames', self.dry('--frames8', '--selector', '.card', ok=False))
            self.assertIn('--frames', self.dry('--frames8', '--thumb', ok=False))
            self.assertIn('--frames 8', self.dry('--record', '--frams', ok=False))
            self.assertIn('--stitch before.png', self.dry('--stitc', ok=False))

    def test_stitch_scale_crop_forms_and_actionable_errors(self):
        with tempfile.TemporaryDirectory(prefix='oil-stitch-scale-cli-') as temp:
            image = Path(temp) / 'image with spaces.png'
            image.write_bytes(b'decode only on render')

            def run(*args, ok=True):
                result = subprocess.run([NODE, str(SCRIPT), *args, '--dry-run'], cwd=ROOT,
                                        capture_output=True, text=True, timeout=10, encoding='utf-8')
                self.assertEqual(result.returncode, 0 if ok else 1, result.stdout + result.stderr)
                if not ok:
                    self.assertIn('收到', result.stderr)
                    self.assertIn('例如', result.stderr)
                    self.assertIn('node scripts/shoot.mjs --stitch', result.stderr)
                return json.loads(result.stdout) if ok else result.stderr

            for crop in ('10,20,300,200', '10 20 300 200', '[10px，20px，300px，200px]', '10×20×300×200', '10 px 20 px 300 px 200 px'):
                plan = run('--stitch', str(image), '--match-width240px', '--stitch=' + str(image),
                           '--match-width=300 px', '--crop', crop)
                self.assertEqual([item['matchWidth'] for item in plan['stitch']], [240, 300])
                self.assertEqual(plan['options']['crop'], {'x': 10, 'y': 20, 'width': 300, 'height': 200})
            for scale in ('0.8', '.8x', '80%', '4/5', '0.8×'):
                plan = run('--stitch', str(image), '--scale=' + scale)
                self.assertAlmostEqual(plan['stitch'][0]['scale'], .8)
            for args in [
                ['--scale', '1'], ['--match-width', '240'], ['page.html', '--crop', '0,0,10,10'],
                ['--stitch', str(image), '--scale', '0'], ['--stitch', str(image), '--scale', '1/0'],
                ['--stitch', str(image), '--scale', 'NaN'], ['--stitch', str(image), '--scale'],
                ['--stitch', str(image), '--scale='], ['--stitch', str(image), '--match-width='],
                ['--stitch', str(image), '--match-width', '-20'], ['--stitch', str(image), '--match-width'],
                ['--stitch', str(image), '--scale1', '--scale2'],
                ['--stitch', str(image), '--match-width240', '--stitch', str(image)],
                ['--stitch', str(image), '--match-width240', '--stitch', str(image), '--scale1'],
                ['--stitch', str(image), '--crop', '-1,0,20,20'],
                ['--stitch', str(image), '--crop', '0,0,0,20'],
                ['--stitch', str(image), '--crop', '0,0,20'], ['--stitch', str(image), '--crop'],
                ['--stitch', str(image), '--crop='], ['--stitch', str(image), '--crop', '1px0,0,20,20'],
                ['--stitch', str(image), '--crop', '0,0,20,20', '--crop', '0,0,30,30'],
            ]:
                with self.subTest(args=args):
                    run(*args, ok=False)

    def test_sequence_sampling_is_uniform_and_holds_sparse_frames(self):
        javascript = '''import {readFileSync} from 'node:fs';
const source=readFileSync(process.argv[1],'utf8');
const sample=eval('('+source.slice(source.indexOf('function sequenceFrames('),source.indexOf('function screencastList('))+')');
console.log(JSON.stringify(sample([{name:'red.jpg',t:10},{name:'blue.jpg',t:10.8},{name:'green.jpg',t:11.7}],12,5)));'''
        result = subprocess.run([NODE, '--input-type=module', '-e', javascript, str(SCRIPT)],
                                cwd=ROOT, check=True, capture_output=True, text=True, timeout=10, encoding='utf-8')
        samples = json.loads(result.stdout)
        self.assertEqual([frame['timeMs'] for frame in samples], [0, 500, 1000, 1500, 2000])
        self.assertEqual([frame['path'] for frame in samples], ['red.jpg', 'red.jpg', 'blue.jpg', 'blue.jpg', 'green.jpg'])
        self.assertEqual([frame['sourceTimeMs'] for frame in samples], [0, 0, 800, 800, 1700])



class ShootBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not NODE:
            raise unittest.SkipTest("Node 22+ is not installed")
        cls.browser = find_browser()
        if not cls.browser:
            raise unittest.SkipTest("Chrome, Chromium or Edge is not installed")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="oil-shoot-test-")
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.page = self.folder / "sample.html"
        self.page.write_text('''<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<style>
body { margin: 0; padding: 24px; background: #fde68a; font: 20px sans-serif; }
body[data-state="b"] { background: #bfdbfe; }
button { padding: 16px; }
</style></head><body><h1 id="state"></h1><button id="go">切换</button>
<script>
const state = new URLSearchParams(location.search).get('state') || 'a';
function show(value) {
  document.body.dataset.state = value;
  document.querySelector('#state').textContent = value;
}
show(state);
document.querySelector('#go').onclick = () => show(document.body.dataset.state === 'a' ? 'b' : 'a');
</script></body></html>''', encoding="utf-8")
        self.env = dict(os.environ, CHROME_PATH=self.browser)
        self.profile_root = self.folder / "profiles"
        self.profile_root.mkdir()
        self.env.update(TMPDIR=str(self.profile_root), TMP=str(self.profile_root), TEMP=str(self.profile_root))

    def shoot(self, output, *args):
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), "--out", str(output), *args],
                                cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def audit_sample(self, markup, *args):
        self.page.write_text('<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">'
                             '<link rel="icon" href="data:,"><style>body{font:18px sans-serif}button{font:inherit}</style>'
                             + markup, encoding='utf-8')
        output = self.folder / 'sample-out'
        self.shoot(output, *args)
        return json.loads((output / 'report.json').read_text(encoding='utf-8'))

    def test_touch_and_interaction_lint(self):
        rows = self.audit_sample("""
            <style>.r button{opacity:0}.r:hover button{opacity:1}button:hover{color:red}
            .stats{display:flex}.tiny{cursor:pointer}</style>
            <div class="r">Row<button>More</button></div><button>Normal</button>
            <span role="button">Go</span><div onclick="void 0">Open</div><span class="tiny">Next</span>
            <div onclick="void 0"><button>OK</button></div><span tabindex="0" role="button">Back</span>
            <div class="stats"><div class="metric">45</div><div class="metric">87</div></div>
            <div role="timer">01:23</div><output>28%</output><p>12</p>
            <table><tr><td>42</td></tr><tr><td>88</td></tr></table>
            <script>if(navigator.maxTouchPoints !== (screen.width <= 500 || innerWidth <= 500 ? 5 : 0))
              console.error("unexpected touch points", navigator.maxTouchPoints)</script>
        """, '--size', 'desktop,phone,500x820')
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertNotIn('audit', row)
            self.assertFalse(row['issues'], row)
            rules = {item['rule']: item['count'] for item in row['lint']}
            self.assertEqual(rules.get('hoverOnly', 0), int(row['size'] != '1440x900'), row)
            self.assertEqual(rules['nonNativeClickable'], 3)
            self.assertEqual(rules['tabularNums'], 6)

    def test_audit_shift_and_focus(self):
        row, = self.audit_sample("""
            <style>#bad:focus{outline:none}main{height:260px;background:#ddd}</style>
            <div id="gap"></div><main id="content">
            <button id="bad" onclick="setTimeout(()=>gap.style.height='180px',650)">Save</button>
            <span role="button">Edit</span><button style="opacity:0">Hidden</button></main>
            <script>setTimeout(()=>gap.style.height='100px',800)</script>
        """, '--audit', '--steps', 'click #bad', '--wait', '1000')
        audit = row['audit']
        self.assertGreater(audit['cls'], 0)
        self.assertEqual({s['phase'] for s in audit['shifts']}, {'load', 'steps'}, audit)
        self.assertTrue(any(src['pixels'] == 100 for s in audit['shifts'] for src in s['sources']))
        self.assertEqual({i['rule'] for i in audit['keyboard']['issues']}, {'noFocusRing', 'invisibleFocus'})
        self.assertIn('nonNativeClickable', {i['rule'] for i in row['lint']})

    def test_audit_clean(self):
        row, = self.audit_sample("""
            <style>button:focus-visible{outline:3px solid blue}table{font-variant-numeric:tabular-nums}
            .row .more{visibility:hidden}.row:hover .more{visibility:visible}</style>
            <button>Save</button><div class="row"><button class="more">Edit</button><button>Edit</button></div>
            <table><tr><td>42</td></tr><tr><td>88</td></tr></table><p>Today 123</p>
            <span role="timer" style="font-family:monospace">12:21</span>
        """, '--audit')
        self.assertEqual(row['lint'], [])
        self.assertEqual(row['audit']['cls'], 0)
        self.assertEqual(row['audit']['shifts'], [])
        self.assertEqual(row['audit']['keyboard']['issues'], [])
        self.assertGreaterEqual(len(row['audit']['keyboard']['steps']), 2)

    def test_audit_dynamic_focus_with_compare(self):
        ref = self.folder / "ref.png"
        write_solid_png(ref, 390, 844, (255, 255, 255))
        row, = self.audit_sample("""
            <style>#plain:focus{outline:none}</style>
            <button id="start">Start</button>
            <script>document.querySelector('#start').addEventListener('focus', () =>
              document.body.insertAdjacentHTML('beforeend',
                '<button>OK</button><button style="opacity:0">Hidden</button><button id="plain">Plain</button>'),
              {once:true})</script>
        """, '--audit', '--compare', str(ref))
        walk = row['audit']['keyboard']
        self.assertIn('compare', row)
        self.assertEqual(len({s.get('id') for s in walk['steps'][:4]}), 4)
        self.assertEqual([(i['rule'], i['step']) for i in walk['issues']],
                         [('invisibleFocus', 3), ('noFocusRing', 4)])

    def test_audit_focus_trap_and_loss(self):
        rows = self.audit_sample("""
            <button id="first">First</button><button>Last</button>
            <script>
            if(location.search.includes('trap')) first.onkeydown=e=>e.preventDefault();
            else first.onfocus=()=>first.blur();
            </script>
        """, '--states', 'trap,loss', '--audit')
        rules = {r['state']: [i['rule'] for i in r['audit']['keyboard']['issues']] for r in rows if 'audit' in r}
        self.assertIn('focusTrap', rules['trap'])
        self.assertIn('focusLost', rules['loss'])

    def browser_leftovers(self):
        """Processes still holding this test's temporary profiles, and the profile folders themselves."""
        import time
        needle = self.folder.name
        for _ in range(40):
            if sys.platform == 'win32':
                script = ("Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -and "
                          "$_.CommandLine.Contains('" + needle + "') -and $_.CommandLine.Contains('user-data-dir') } | ForEach-Object { $_.Name }")
                found = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
                                       capture_output=True, text=True, timeout=60, encoding='utf-8', errors='replace').stdout.split()
            else:
                # Other programs' command lines are not ours to decode strictly; only our own folder name matters here.
                listing = subprocess.run(['ps', '-axww', '-o', 'command='], capture_output=True, text=True,
                                         encoding='utf-8', errors='replace').stdout
                found = [line[:120] for line in listing.splitlines() if needle in line and '--user-data-dir=' in line]
            folders = [path.name for path in self.profile_root.glob('oil-shoot-*')]
            if not found and not folders:
                break
            time.sleep(0.25)
        return found, folders

    def assert_no_browser_leftovers(self):
        processes, folders = self.browser_leftovers()
        self.assertEqual(processes, [], 'browser processes were left running')
        self.assertEqual(folders, [], 'temporary profiles were left behind')

    def assert_artifacts(self, output, names):
        for name in names:
            with self.subTest(file=name):
                artifact = output / name
                self.assertTrue(artifact.is_file(), name)
                self.assertGreater(artifact.stat().st_size, 0, name)
                if artifact.suffix == ".png":
                    self.assertTrue(artifact.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), name)
                elif artifact.suffix == ".jpg":
                    self.assertTrue(artifact.read_bytes().startswith(b"\xff\xd8"), name)

    def shoot_targets(self, output, targets, *args, cwd=ROOT):
        result = subprocess.run([NODE, str(SCRIPT), *map(str, targets), '--out', str(output), *args],
                                cwd=cwd, env=self.env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_selector_crops_first_visible_element_and_scrolls(self):
        import struct
        self.page.write_text('''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><style>
body{margin:0;min-height:2600px;background:#f00;scroll-behavior:smooth}
header{position:sticky;top:0;height:60px;background:#f00;z-index:10}
.card{position:absolute;top:1800px;left:30px;width:160px;height:100px;background:#00ff00}
.tall{position:absolute;top:1100px;left:30px;width:160px;height:600px;background:#00ff00}
</style><header>Sticky</header><div class="card" hidden></div><div class="card">Save</div>
<div class="tall">Tall card</div>
<div class="card" style="top:2100px;background:blue">Later</div>
<script>Object.defineProperty(document,'images',{get(){
if(scrollY<1)console.error('selector-did-not-scroll');return [];}})</script>''', encoding='utf-8')
        for selector, extra, size in [('.card', (), (160, 100)), ('text=Save', ('--thumb',), (80, 50)),
                                      ('.tall', (), (160, 600)),
                                      ('div:text-is("Save")', ('--mask', '--mark', '.card'), (160, 100))]:
            with self.subTest(selector=selector):
                output = self.folder / ('crop-' + str(size[0]) + '-' + str(size[1]) + '-' + str(len(extra)))
                self.shoot(output, '--selector', selector, *extra)
                report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
                self.assertEqual(report[0]['issues'], [])
                self.assertEqual(struct.unpack('>II', (output / 'page.png').read_bytes()[16:24]), size)
                if shutil.which('ffmpeg'):
                    self.assertEqual(self.frame_pixel(output / 'page.png', size[0] - 10, 10), (0, 255, 0))
                    self.assertEqual(self.frame_pixel(output / 'page.png', 10, 80 if size[1] >= 100 else 40), (0, 255, 0))
                if '--mask' in extra:
                    for file in ('page-masked.png', 'page-marked.png'):
                        self.assertEqual(struct.unpack('>II', (output / file).read_bytes()[16:24]), size)
        self.assert_no_browser_leftovers()

    def test_selector_missing_hidden_and_zero_size_fail(self):
        self.page.write_text('<!doctype html><div hidden id="hidden">Hidden</div>'
                             '<div id="zero" style="width:0;height:0"></div>', encoding='utf-8')
        for selector, diagnostic in [('.missing', '找不到元素'), ('#hidden', '不可见'), ('#zero', '尺寸为 0')]:
            with self.subTest(selector=selector):
                result = self.run_failure(self.folder / 'bad-crop', '--selector', selector)
                self.assertIn('--selector', result.stderr)
                self.assertIn(diagnostic, result.stderr)
        self.assert_no_browser_leftovers()

    def test_multi_target_shared_server_browser_and_auto_sheet(self):
        # Local storage survives navigation only when both the browser profile and
        # server origin stay the same. The next page requires its predecessor's count.
        import struct
        pages = []
        for index, (name, color) in enumerate([('a', '#ff0000'), ('b', '#00ff00'), ('c', '#0000ff')]):
            page = self.folder / name / (name + '.html')
            page.parent.mkdir()
            page.write_text(f'''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><style>body{{margin:0;background:{color}}}</style><div>候选 {name}</div>
<script>
const count=Number(localStorage.getItem('count') || 0);
if(count!=={index}) console.error('browser-or-server-restarted');
localStorage.setItem('count',String(count+1));
fetch('../shared.txt').then(r=>r.text()).then(t=>{{if(t!=='shared')console.error('shared-root-missing')}});
</script>''', encoding='utf-8')
            pages.append(page)
        (self.folder / 'shared.txt').write_text('shared', encoding='utf-8')
        output = self.folder / 'batch'
        result = self.shoot_targets(output, pages, '--thumb', '--concurrency', '1')
        self.assert_artifacts(output, ('a.png', 'b.png', 'c.png', 'sheet.png'))
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual([r['file'] for r in report], ['a.png', 'b.png', 'c.png', 'sheet.png'])
        self.assertTrue(all(not r['issues'] for r in report), report)
        overview = report[-1]
        self.assertEqual(overview['columns'], 3)
        self.assertEqual([item['label'] for item in overview['items']], ['a', 'b', 'c'])
        self.assertEqual(struct.unpack('>II', (output / 'sheet.png').read_bytes()[16:24]),
                         (overview['width'], overview['height']))
        if shutil.which('ffmpeg'):
            for tile, color in zip(overview['items'], [(255, 0, 0), (0, 255, 0), (0, 0, 255)]):
                self.assertEqual(self.frame_pixel(output / 'sheet.png', tile['x'] + 10, tile['y'] + 100), color)
        self.assertIn('[4/4] sheet.png', result.stderr)
        output = self.folder / 'comma'
        self.shoot_targets(output, [','.join(map(str, pages[:2]))], '--thumb', '--no-sheet')
        self.assert_artifacts(output, ('a.png', 'b.png'))
        self.assertFalse((output / 'sheet.png').exists())
        self.assert_no_browser_leftovers()

    def test_explore_directory_manifest_and_index_browser(self):
        folder = self.folder / 'explore'
        folder.mkdir()
        for file in ('a.html', 'b.html', 'style-explorer.html'):
            (folder / file).write_bytes(self.page.read_bytes())
        output = self.folder / 'scanned'
        self.shoot_targets(output, [folder], '--thumb')
        self.assert_artifacts(output, ('a.png', 'b.png', 'sheet.png'))
        self.assertFalse((output / 'style-explorer.png').exists())
        (folder / 'index.html').write_bytes(self.page.read_bytes())
        output = self.folder / 'index'
        self.shoot_targets(output, [folder], '--thumb')
        self.assert_artifacts(output, ('page.png',))
        self.assertFalse((output / 'sheet.png').exists())
        manifest = folder / 'manifest.json'
        manifest.write_text(json.dumps({'candidates': [
            {'kind': 'html', 'source': 'a.html', 'id': 'sheet', 'name': '方向甲'},
            {'kind': 'html', 'source': 'b.html', 'id': 'sheet', 'name': '方向乙'},
        ]}), encoding='utf-8')
        for i, target in enumerate((folder, manifest)):
            output = self.folder / f'manifest-{i}'
            self.shoot_targets(output, [target], '--thumb', '--selector', '#go')
            self.assert_artifacts(output, ('sheet-2.png', 'sheet-3.png', 'sheet.png'))
            report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
            self.assertEqual([tile['label'] for tile in report[-1]['items']], ['方向甲', '方向乙'])
        self.assert_no_browser_leftovers()

    def test_states_masks_and_sheets(self):
        output = self.folder / "shots"
        self.shoot(output, "--states", "a,b", "--mask", "--sheet")
        self.assert_artifacts(output, (
            "a.png", "b.png", "a-masked.png", "b-masked.png",
            "sheet.png", "sheet-masked.png", "report.json",
        ))
        report = json.loads((output / "report.json").read_text(encoding="utf-8"))
        self.assertEqual([entry["state"] for entry in report], ["a", "b"])
        self.assertEqual([entry["issues"] for entry in report], [[], []])
        self.assertEqual([entry["lint"] for entry in report], [[], []])
        self.assertNotEqual((output / "a.png").read_bytes(), (output / "b.png").read_bytes())
        self.assertNotEqual((output / "a.png").read_bytes(), (output / "a-masked.png").read_bytes())
        self.assertEqual(list(self.profile_root.glob("oil-shoot-*")), [], "Temporary browser profiles leaked")

    def test_stitch_local_images_without_page_preserves_order_ratio_and_chinese_labels(self):
        import struct
        first, second, third = self.folder / "前 'one.png", self.folder / 'after.png', self.folder / 'square.png'
        write_solid_png(first, 120, 60, (255, 0, 0))
        write_solid_png(second, 60, 120, (0, 0, 255))
        write_solid_png(third, 90, 90, (0, 255, 0))
        output = self.folder / 'stitch'
        result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(first), '--label', '修改前',
                                 '--stitch', str(second), '--label', '修改后', '--stitch', str(third),
                                 '--columns', '2', '--out', str(output)], cwd=ROOT, env=self.env,
                                capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(report['file'], 'stitch.png')
        self.assertEqual(report['columns'], 2)
        self.assertEqual(report['issues'], [])
        self.assertEqual([item['label'] for item in report['items']], ['修改前', '修改后', ''])
        self.assertEqual([(item['width'], item['height']) for item in report['items']], [(120, 60), (60, 120), (90, 90)])
        self.assertEqual(struct.unpack('>II', (output / 'stitch.png').read_bytes()[16:24]), (report['width'], report['height']))
        self.assertEqual({p.name for p in output.iterdir()}, {'stitch.png', 'report.json'})
        if shutil.which('ffmpeg'):
            for item, color in zip(report['items'], [(255, 0, 0), (0, 0, 255), (0, 255, 0)]):
                self.assertEqual(self.frame_pixel(output / 'stitch.png', item['x'] + item['width'] // 2,
                                                 item['y'] + item['height'] // 2), color)
            captions = []
            for item in report['items'][:2]:
                left = 24 + (0 if item is report['items'][0] else 176)
                crop = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(output / 'stitch.png'),
                                       '-vf', f"crop=160:24:{left}:{item['labelY']}", '-frames:v', '1',
                                       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True, timeout=10).stdout
                captions.append(crop)
            self.assertNotEqual(captions[0], captions[1], 'Different Chinese glyphs must not render as identical missing-font boxes')
        self.assert_no_browser_leftovers()

    def test_stitch_normalizes_common_elements_and_crops_after_scaling(self):
        # Different overall widths with the same content rendered at 1x and 2x.
        first, second = self.folder / 'reference.svg', self.folder / 'screenshot.svg'
        for path, width, height, view_width in [(first, 1000, 700, 1000), (second, 1600, 1400, 800)]:
            path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                            f'viewBox="0 0 {view_width} 700"><rect width="100%" height="100%" fill="lime"/>'
                            '<rect width="100" height="700" fill="red"/></svg>', encoding='utf-8')
        for name, first_options, second_options, crop, expected in [
            ('widths', ['--match-width', '100px'], ['--match-width200'], [], [(640, 448), (512, 448)]),
            ('crop', ['--scale', '1'], ['--scale', '50%'], ['--crop', '25,20,500,300'], [(500, 300), (500, 300)]),
        ]:
            with self.subTest(name=name):
                output = self.folder / name
                result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(first), *first_options,
                                         '--stitch', str(second), *second_options, *crop, '--out', str(output)],
                                        cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=30, encoding='utf-8')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
                self.assertEqual([(item['width'], item['height']) for item in report['items']], expected)
                self.assertEqual([item['scale'] for item in report['items']], [1, .5])
                a, b = report['items']
                self.assertAlmostEqual(a['renderScale'] * 100, b['renderScale'] * 200)
                if crop:
                    self.assertEqual(a['sourceCrop'], {'x': 25, 'y': 20, 'width': 500, 'height': 300})
                    self.assertEqual(b['sourceCrop'], {'x': 50, 'y': 40, 'width': 1000, 'height': 600})
                if shutil.which('ffmpeg'):
                    boundary = 75 if crop else 64
                    for item in report['items']:
                        self.assertEqual(self.frame_pixel(output / 'stitch.png', item['x'] + boundary - 2, item['y'] + 10), (255, 0, 0))
                        self.assertEqual(self.frame_pixel(output / 'stitch.png', item['x'] + boundary + 2, item['y'] + 10), (0, 255, 0))
        for options, hint in [(['--crop', '0,0,1200,300'], '裁切超出图片'),
                              (['--match-width', '2000'], '共有元素宽超出原图宽')]:
            output = self.folder / 'invalid'
            result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(first), *options, '--out', str(output)],
                                    cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=30, encoding='utf-8')
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(hint, result.stderr)
            self.assertIn('例如 node scripts/shoot.mjs', result.stderr)
            self.assertFalse((output / 'stitch.png').exists())
        self.assert_no_browser_leftovers()

    def test_stitch_wraps_labels_and_reports_decode_errors(self):
        image = self.folder / 'sample.svg'
        image.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="500"><rect width="1000" height="500" fill="red"/></svg>', encoding='utf-8')
        output = self.folder / 'wrapped'
        result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(image), '--label', '中文标注' * 30,
                                 '--columns', '5', '--out', str(output)], cwd=ROOT, env=self.env,
                                capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(report['columns'], 1)
        self.assertEqual((report['items'][0]['width'], report['items'][0]['height']), (640, 320))
        self.assertGreater(report['items'][0]['labelHeight'], 32)
        self.assertGreaterEqual(report['height'], report['items'][0]['y'] + 320 + report['items'][0]['labelHeight'])
        image.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="1"><rect width="1500" height="1" fill="red"/></svg>', encoding='utf-8')
        thin = self.folder / 'thin'
        result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(image), '--out', str(thin)],
                                cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        tile = json.loads((thin / 'report.json').read_text(encoding='utf-8'))[0]['items'][0]
        self.assertEqual((tile['width'], tile['height']), (640, 1))
        corrupt = self.folder / 'corrupt.png'
        corrupt.write_bytes(b'not an image')
        result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(image), '--stitch', str(corrupt),
                                 '--out', str(self.folder / 'corrupt')], cwd=ROOT, env=self.env,
                                capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('第 2 张图片无法解码，收到 ' + str(corrupt), result.stderr)
        self.assertIn('例如 --stitch before.png', result.stderr)
        self.assert_no_browser_leftovers()

    def test_stitch_columns1_keeps_original_width(self):
        image = self.folder / 'wide.svg'
        image.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="500"><rect width="1000" height="500" fill="red"/></svg>', encoding='utf-8')
        output = self.folder / 'cols1'
        result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(image), '--columns', '1', '--out', str(output)], cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual((report['items'][0]['width'], report['items'][0]['height']), (1000, 500))
        self.assertGreater(report['width'], 640)
        # with --match-width, 640 cap still applies (normalized)
        output2 = self.folder / 'cols1mw'
        result = subprocess.run([NODE, str(SCRIPT), '--stitch', str(image), '--match-width', '1000', '--columns', '1', '--out', str(output2)], cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report2 = json.loads((output2 / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertLessEqual(report2['items'][0]['width'], 640)
        self.assert_no_browser_leftovers()

    def test_mark_draws_numbered_boxes_without_touching_plain_shot(self):
        output = self.folder / "marked"
        result = self.shoot(output, "--mark", "#go; h1")
        self.assert_artifacts(output, ("page.png", "page-marked.png"))
        self.assertIn("page-marked.png", result.stdout)
        self.assertNotEqual((output / "page.png").read_bytes(), (output / "page-marked.png").read_bytes())
        plain = self.folder / "plain"
        self.shoot(plain)
        self.assertEqual((output / "page.png").read_bytes(), (plain / "page.png").read_bytes(),
                         "Marks must not leak into the plain screenshot")

    def test_mark_accepts_explicit_numbers(self):
        numbered, by_order, reversed_order = self.folder / "numbered", self.folder / "by-order", self.folder / "reversed"
        self.shoot(numbered, "--mark", "2=#go; 1=h1")
        self.shoot(by_order, "--mark", "h1; #go")
        self.shoot(reversed_order, "--mark", "#go; h1")
        self.assertEqual((numbered / "page-marked.png").read_bytes(), (by_order / "page-marked.png").read_bytes())
        self.assertNotEqual((numbered / "page-marked.png").read_bytes(), (reversed_order / "page-marked.png").read_bytes(),
                            "Explicit numbers must decide the labels, not the order")

    def test_mark_reports_missing_elements(self):
        output = self.folder / "missing"
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), "--out", str(output), "--mark", "#go; .nope"],
                                cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".nope", result.stderr)

    def test_force_overwrites_existing_output(self):
        output = self.folder / "shots"
        output.mkdir()
        (output / "page.png").write_bytes(b"old screenshot")
        self.shoot(output, "--force")
        self.assert_artifacts(output, ("page.png", "report.json"))

    def test_thumb_and_file_url_resolution(self):
        import struct
        output = self.folder / "thumb-shots"
        result = subprocess.run([NODE, str(SCRIPT), self.page.as_uri(), "--size", "desktop", "--thumb", "--out", str(output)],
                                cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=60, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_artifacts(output, ("page.png", "report.json"))
        report = json.loads((output / "report.json").read_text(encoding="utf-8"))[0]
        self.assertTrue(report.get("thumb"))
        self.assertEqual(report["lint"], [])
        self.assertEqual(struct.unpack(">II", (output / "page.png").read_bytes()[16:24]), (720, 450))
        self.assert_no_browser_leftovers()

    def test_local_query_hash_survive_preview_query_states_and_batch_names(self):
        site = self.folder / 'local space % #'
        site.mkdir()
        page = site / 'index.html'
        page.write_text('''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<p>Local address probe</p><script>
const q=new URLSearchParams(location.search);
if(q.get('season')!=='summer' || q.getAll('tag').join('|')!=='one|two' ||
   q.get('escaped')!=='a+b&#?' || q.get('extra')!=='two words' ||
   q.get('override')!=='new' || q.getAll('multi').join('|')!=='x|y' ||
   !['idle','done'].includes(q.get('state')) || location.hash!=='#top%20detail') console.error('ADDRESS_LOST');
console.error('ADDRESS_OK:'+q.get('state'));
</script>''', encoding='utf-8')
        # Relative paths treat percent signs literally; file URLs decode them only in the path.
        relative_page = site / 'relative %.html'
        relative_page.write_bytes(page.read_bytes())
        suffix = '?season=summer&tag=one&tag=two&escaped=a%2Bb%26%23%3F&override=old&state=old#top%20detail'
        targets = [page.as_uri() + suffix, os.path.relpath(relative_page, self.folder) + suffix]
        output = self.folder / 'address-merge'
        self.shoot_targets(output, targets, '--root', str(self.folder), '--size', '800x600', '--no-sheet',
                           '--query', 'extra=two+words&override=new&multi=x&multi=y', '--states', 'idle,done',
                           cwd=self.folder)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual([r['file'] for r in report],
                         ['index-idle.png', 'index-done.png', 'relative %-idle.png', 'relative %-done.png'])
        for entry, state in zip(report, ['idle', 'done', 'idle', 'done']):
            self.assertEqual(entry['issues'], ['控制台错误：ADDRESS_OK:' + state])
            self.assertEqual(entry['lint'], [])
        self.assert_artifacts(output, [r['file'] for r in report])

    def test_local_query_hash_are_preserved_without_merge_and_in_manifest(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><p>Raw address probe</p><script>
console.error(location.search+location.hash);
</script>''', encoding='utf-8')
        suffix = '?season=summer&raw=a%20b&raw=%2f%3f#top%20detail'
        relative_suffix = suffix.replace('?', '?source=relative&', 1)
        output = self.folder / 'raw-address'
        self.shoot_targets(output, [self.page.as_uri() + suffix, os.path.relpath(self.page, self.folder) + relative_suffix],
                           '--no-sheet', cwd=self.folder)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual([r['file'] for r in report], ['sample.png', 'sample-2.png'])
        self.assertEqual([r['issues'] for r in report], [['控制台错误：' + value] for value in (suffix, relative_suffix)])
        manifest = self.folder / 'manifest.json'
        manifest.write_text(json.dumps({'candidates': [{'source': 'sample.html' + suffix}]}), encoding='utf-8')
        output = self.folder / 'manifest-address'
        self.shoot_targets(output, [manifest])
        entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(entry['file'], 'sample.png')
        self.assertEqual(entry['issues'], ['控制台错误：' + suffix])

    def test_local_query_hash_do_not_bypass_explicit_root(self):
        root = self.folder / 'allowed'
        root.mkdir()
        link = root / 'escape.html'
        link.symlink_to(self.page)
        for page in (self.page, link):
            for address in (page.as_uri(), os.path.relpath(page, self.folder)):
                with self.subTest(address=address):
                    result = subprocess.run([NODE, str(SCRIPT), address + '?season=summer#top', '--root', str(root),
                                             '--out', str(self.folder / 'denied')], cwd=self.folder, env=self.env,
                                            capture_output=True, text=True, timeout=20, encoding='utf-8')
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('本地目标不在 --root 内', result.stderr)
                    self.assertNotIn('找不到文件', result.stderr)
        self.assert_no_browser_leftovers()

    def test_preview_denies_sibling_paths_and_escaping_symlinks(self):
        outside = Path(str(self.folder) + '-private')
        outside.mkdir()
        self.addCleanup(shutil.rmtree, outside)
        (outside / 'secret.txt').write_text('test-only-secret', encoding='utf-8')
        (self.folder / 'leak.txt').symlink_to(outside / 'secret.txt')
        (self.folder / 'nested').mkdir()
        (self.folder / 'nested/okay.txt').write_text('allowed-resource', encoding='utf-8')
        (self.folder / '.env.production.local').write_text('synthetic-secret', encoding='utf-8')
        (self.folder / '.git').mkdir()
        (self.folder / '.git/config').write_text('synthetic-git-config', encoding='utf-8')
        (self.folder / 'credentials.json').write_text('{"token":"synthetic"}', encoding='utf-8')
        (self.folder / 'server.pem').write_text('synthetic-private-key', encoding='utf-8')
        (self.folder / 'env.txt').symlink_to(self.folder / '.env.production.local')
        (self.folder / 'nested/hidden').symlink_to(self.folder / '.git', target_is_directory=True)
        (self.folder / 'nested/module.mjs').write_text('export const value = "module-works";', encoding='utf-8')
        blocked = ['/..%2f' + outside.name + '%2fsecret.txt', '/leak.txt', '/%E0%A4%A',
                   '/.env.production.local', '/%2eenv.production.local', '/.git/config',
                   '/credentials.json', '/server.pem', '/env.txt', '/nested/hidden/config']
        probe = '''<script>(async () => {
          for (const path of PATHS) {
            const response = await fetch(path);
            if (response.status !== 404) console.error('SECURITY_LEAK:' + path);
          }
          const allowed = await fetch('/nested/okay.txt');
          if (await allowed.text() !== 'allowed-resource') console.error('LEGIT_RESOURCE_BLOCKED');
          const module = await import('/nested/module.mjs');
          if (module.value !== 'module-works') console.error('LEGIT_RESOURCE_BLOCKED');
          console.error('AUDIT_FINISHED');
        })().catch(() => console.error('AUDIT_FAILED'));</script>'''.replace('PATHS', json.dumps(blocked))
        self.page.write_text(self.page.read_text(encoding='utf-8').replace('</body>', probe + '</body>'), encoding='utf-8')
        output = self.folder / 'boundary-shots'
        self.shoot(output, '--wait', '4000')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        issues = '\n'.join(report[0]['issues'])
        self.assertIn('AUDIT_FINISHED', issues)
        for marker in ('SECURITY_LEAK', 'LEGIT_RESOURCE_BLOCKED', 'AUDIT_FAILED'):
            self.assertNotIn(marker, issues)

    def test_state_labels_do_not_become_output_paths(self):
        output = self.folder / 'safe-states'
        states = ['../escaped', '<label & "quoted">']
        self.shoot(output, '--states', ','.join(states), '--mask', '--sheet')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual([entry['state'] for entry in report], states)
        for entry in report:
            self.assertRegex(entry['file'], r'^state-\d+-[0-9a-f]{12}\.png$')
            self.assertTrue((output / entry['file']).is_file())
        self.assertFalse((self.folder / 'escaped.png').exists())
        self.assert_artifacts(output, ('sheet.png', 'sheet-masked.png'))

    def test_type_accepts_selectors_with_quotes(self):
        self.page.write_text(self.page.read_text(encoding='utf-8').replace('</body>', '<input data-x="value"></body>'), encoding='utf-8')
        output = self.folder / 'quoted-selector'
        self.shoot(output, '--steps', '''type 'input[data-x="value"]' hello''')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(report[0]['issues'], [])

    def test_record_steps(self):
        output = self.folder / "record's output"
        result = self.shoot(output, "--record", "--steps", "click #go; wait 300", "--hold", "300")
        self.assert_artifacts(output, ("motion-start.jpg", "motion-mid.jpg", "motion-end.jpg"))
        self.assertNotEqual((output / "motion-start.jpg").read_bytes(), (output / "motion-end.jpg").read_bytes())
        report = json.loads((output / "report.json").read_text(encoding="utf-8"))
        self.assertEqual([entry["issues"] for entry in report], [[]])
        self.assertNotIn('sequence', report[0])
        self.assertEqual(list(output.glob('*sequence*')), [], 'Default recordings must not create a sequence image')
        self.assertEqual(list(self.profile_root.glob("oil-shoot-*")), [], "Temporary browser profiles leaked")
        if shutil.which("ffmpeg"):
            self.assertTrue((output / "record.mp4").is_file(), result.stdout + result.stderr)
            self.assert_artifacts(output, ("record.mp4",))

    def frame_pixel(self, path, x=20, y=20):
        result = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf',
                                 f'format=rgb24,crop=1:1:{x}:{y}', '-frames:v', '1',
                                 '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        self.assertEqual(len(result.stdout), 3)
        return tuple(result.stdout)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed for recording and pixel checks')
    def test_record_sequence_has_uniform_times_original_ratios_and_named_zoom_files(self):
        output = self.folder / 'sequence'
        self.shoot(output, '--record', '--steps', 'go: click #go', '--zoom', '1,2',
                   '--hold', '250', '--frames', '5', '--columns', '2')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(len(report), 2)
        self.assertEqual([item['sequence']['file'] for item in report], ['motion-go-sequence.png', 'motion-go-@2x-sequence.png'])
        for entry in report:
            sequence = entry['sequence']
            self.assertEqual(sequence['columns'], 2)
            self.assertEqual(len(sequence['items']), 5)
            times = [frame['timeMs'] for frame in sequence['frames']]
            self.assertEqual(times[0], 0)
            self.assertEqual(times[-1], entry['durationMs'])
            intervals = [b - a for a, b in zip(times, times[1:])]
            self.assertLessEqual(max(intervals) - min(intervals), 1)
            for sample, tile in zip(sequence['frames'], sequence['items']):
                self.assertLessEqual(sample['sourceTimeMs'], sample['timeMs'] + 1)
                self.assertEqual(tile['label'], f"{sample['timeMs'] / 1000:.3f} s")
                self.assertAlmostEqual(tile['width'] / tile['height'], 390 / 844, delta=.002)
                self.assertGreater(tile['labelHeight'], 0)
                self.assertLessEqual(tile['y'] + tile['height'] + tile['labelHeight'], sequence['height'])
            self.assert_artifacts(output, (sequence['file'], entry['frames']['start']['file'], entry['frames']['mid']['file'], entry['frames']['end']['file']))
            last = sequence['items'][-1]
            pixel = self.frame_pixel(output / sequence['file'], last['x'] + last['width'] - 10, last['y'] + last['height'] - 10)
            end = self.frame_pixel(output / entry['frames']['end']['file'], 300, 800)
            self.assertTrue(all(abs(a - b) < 8 for a, b in zip(pixel, end)), (pixel, end))
            first = sequence['items'][0]
            self.assertNotEqual(pixel, self.frame_pixel(output / sequence['file'], first['x'] + first['width'] - 10, first['y'] + first['height'] - 10))
        self.assertEqual(list(output.glob('frames*')), [])
        self.assert_no_browser_leftovers()

    def test_record_sequence_unnamed_filename_and_default_columns(self):
        output = self.folder / 'unnamed-sequence'
        self.shoot(output, '--record', '--hold', '100', '--frames', '5')
        entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(entry['sequence']['file'], 'motion-sequence.png')
        self.assertEqual(entry['sequence']['columns'], 4)
        self.assert_artifacts(output, ('motion-sequence.png', 'motion-start.jpg', 'motion-mid.jpg', 'motion-end.jpg'))
        self.assertEqual(list(output.glob('frames*')), [])

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed for evidence recording')
    def test_sequence_png_respects_evidence_filename_collisions(self):
        output = self.folder / 'sequence-collision'
        self.shoot(output, '--evidence', '--record', '--states', 'motion-entry-sequence', '--hold', '100', '--frames', '2')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        sequence = next(item['sequence'] for item in report if 'sequence' in item)
        self.assertEqual(sequence['file'], 'motion-entry-2-sequence.png')
        self.assert_artifacts(output, ('motion-entry-sequence.png', sequence['file'], 'record-entry-2.mp4'))
        self.assertNotEqual((output / 'motion-entry-sequence.png').read_bytes(), (output / sequence['file']).read_bytes())

    def test_frames_without_record_skips_encoder_for_actions_and_evidence(self):
        # Fail on any encoder invocation, even ffmpeg -version; frames must work without it.
        hook = self.folder / 'no-encoder.mjs'
        hook.write_text('''import cp from 'node:child_process'; import {syncBuiltinESMExports} from 'node:module';
const spawn = cp.spawn;
cp.spawn = function(file, ...args) { if (file === 'ffmpeg') throw new Error('encoder must not run'); return spawn.call(this, file, ...args); };
syncBuiltinESMExports();''', encoding='utf-8')
        self.env['NODE_OPTIONS'] = '--import=' + hook.as_uri()
        for name, extra in [('actions', []), ('evidence', ['--evidence'])]:
            with self.subTest(name=name):
                output = self.folder / name
                result = self.shoot(output, '--frames', '3', '--hold', '100', '--steps', 'go: click #go', *extra)
                report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
                sequences = [entry['sequence'] for entry in report if 'sequence' in entry]
                self.assertEqual(len(sequences), 2 if extra else 1)
                self.assertIn('未编码视频', result.stdout)
                self.assertEqual(list(output.glob('*.mp4')), [])
                self.assertEqual(list(output.glob('frames*')), [])
                for sequence in sequences:
                    self.assert_artifacts(output, [sequence['file']])
                    self.assertEqual(len(sequence['items']), 3)
                self.assertEqual([entry['issues'] for entry in report if 'sequence' in entry], [[] for _ in sequences])
        self.assert_no_browser_leftovers()

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed to inspect frame pixels')
    def test_record_frames_follow_last_action_and_capture_short_feedback(self):
        if os.environ.get('OIL_SHOOT_SLOW_HOST'):
            self.skipTest('needs real-time frame capture: a 0.36s flash is missed on slow hosted runners')
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
body{margin:0}#box{position:absolute;left:20px;top:20px;width:120px;height:120px;background:red}
#box.prepared{background:lime}#box.feedback{animation:shake .36s linear}
@keyframes shake{0%,100%{background:red;transform:none}25%,75%{background:blue;transform:translateX(40px)}}
#controls{position:absolute;top:180px}#drag{display:inline-block;width:80px;height:30px}
#tail:hover{animation:tail .8s linear}@keyframes tail{from{opacity:.3}to{opacity:1}}
@keyframes loop{to{transform:rotate(360deg)}}#loop{position:absolute;top:270px;width:40px;height:40px;background:gray;animation:loop 2s linear infinite}
</style><div id="box"></div><div id="controls"><button id="prepare">Prepare</button>
<button id="click">Click</button><button id="double">Double</button><div id="drag">Drag</div>
<input id="edit" value="old"><select id="choice"><option value="a">A</option><option value="b">B</option></select>
<button id="tail">Tail</button></div><div id="loop"></div><script>
const box=document.querySelector('#box');
const feedback=()=>{box.className='feedback'};
document.querySelector('#prepare').onclick=()=>box.className='prepared';
document.querySelector('#click').onclick=feedback;
document.querySelector('#double').ondblclick=feedback;
document.querySelector('#drag').onmouseup=feedback;
document.querySelector('#edit').oninput=feedback;
document.querySelector('#choice').onchange=feedback;
addEventListener('keydown',e=>{if(e.key==='Enter')feedback()});
</script>''', encoding='utf-8')
        actions = [('click #click', 'click'), ('dblclick #double', 'dblclick'),
                   ('drag #drag 20 0', 'drag'), ('type #edit X', 'type'),
                   ('fill #edit replacement', 'fill'), ('select #choice b', 'select'), ('key Enter', 'key')]
        for raw, action in actions:
            with self.subTest(action=action):
                output = self.folder / action
                self.shoot(output, '--size', 'desktop', '--record', '--wait', '0', '--hold', '100',
                           '--steps', f'click #prepare; wait 700; {raw}; wait 500; hover #tail; scroll 0')
                entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
                self.assertEqual(entry['sampling'], {'mode': 'action', 'step': 3, 'action': action, 'raw': raw})
                self.assertEqual(entry['issues'], [])
                frames = entry['frames']
                self.assertGreater(frames['start']['timeMs'], 1000)
                self.assertLess(frames['start']['timeMs'], frames['mid']['timeMs'])
                self.assertLess(frames['mid']['timeMs'], frames['end']['timeMs'])
                self.assertEqual(frames['end']['timeMs'], entry['durationMs'])
                self.assertGreater(frames['end']['timeMs'] - frames['mid']['timeMs'], 500)
                before = self.frame_pixel(output / frames['start']['file'], 80, 80)
                middle = self.frame_pixel(output / frames['mid']['file'], 80, 80)
                after = self.frame_pixel(output / frames['end']['file'], 80, 80)
                self.assertGreater(before[1], 220, before)
                self.assertLess(before[0], 40, before)
                self.assertGreater(middle[2], 170, middle)
                self.assertLess(middle[0], 100, middle)
                self.assertGreater(after[0], 220, after)
                self.assertLess(after[2], 40, after)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed to inspect frame pixels')
    def test_entry_recording_starts_white_when_the_browser_is_in_dark_mode(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX launch wrapper; on Windows the CI job with the dark system theme covers this')
        import shlex
        # A dark system theme makes the browser paint about:blank dark grey. The opening frame of an entry
        # recording must not depend on the host theme.
        wrapper = self.folder / 'dark-browser'
        wrapper.write_text('#!/bin/sh\nexec ' + shlex.quote(self.browser) + ' --force-dark-mode "$@"\n', encoding='utf-8')
        wrapper.chmod(0o755)
        self.page.write_text('<!doctype html><link rel="icon" href="data:,"><style>body{margin:0;background:#ffd000}</style><p>entry</p>', encoding='utf-8')
        output = self.folder / 'dark-entry'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--record', '--entry', '--wait', '0', '--hold', '50'],
                                cwd=ROOT, env=dict(self.env, CHROME_PATH=str(wrapper)), capture_output=True, text=True, encoding='utf-8', timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        first = self.frame_pixel(output / 'record.mp4')
        self.assertTrue(all(channel > 245 for channel in first), first)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed to inspect frame pixels')
    def test_entry_frames_span_content_to_stable(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
body{margin:0;background:#ffd000}#box{width:200px;height:200px;background:blue;animation:appear .6s linear both}
@keyframes appear{from{opacity:0}to{opacity:1}}
</style><div id="box"></div>''', encoding='utf-8')
        output = self.folder / 'entry-timing'
        self.shoot(output, '--record', '--entry', '--wait', '0', '--hold', '50')
        entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(entry['sampling'], {'mode': 'entry'})
        frames = entry['frames']
        self.assertLess(frames['start']['timeMs'], frames['mid']['timeMs'])
        self.assertLess(frames['mid']['timeMs'], frames['end']['timeMs'])
        self.assertEqual(frames['end']['timeMs'], entry['durationMs'])
        self.assertGreater(entry['durationMs'], 600)
        first = self.frame_pixel(output / 'record.mp4')
        self.assertTrue(all(channel > 245 for channel in first), first)
        start = self.frame_pixel(output / frames['start']['file'])
        middle = self.frame_pixel(output / frames['mid']['file'])
        end = self.frame_pixel(output / frames['end']['file'])
        self.assertGreater(start[0], middle[0] + 30, (start, middle))
        self.assertGreater(middle[0], end[0] + 30, (middle, end))
        self.assertLess(end[0], 20, end)
        self.assertGreater(end[2], 230, end)

    def test_record_without_changing_actions_keeps_head_middle_tail_sampling(self):
        output = self.folder / 'no-action-timing'
        self.shoot(output, '--record', '--steps', 'wait 200; hover #go', '--hold', '100')
        entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(entry['sampling'], {'mode': 'recording'})
        frames = entry['frames']
        self.assertEqual(frames['start']['timeMs'], 0)
        self.assertLessEqual(frames['start']['timeMs'], frames['mid']['timeMs'])
        self.assertLessEqual(frames['mid']['timeMs'], frames['end']['timeMs'])
        self.assertLessEqual(frames['end']['timeMs'], entry['durationMs'])
        self.assertEqual((output / frames['start']['file']).read_bytes(), (output / frames['end']['file']).read_bytes())

    def test_mask_preserves_current_color_icons(self):
        self.page.write_text('''<!doctype html><html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,"></head><body>
<svg width="80" height="80" viewBox="0 0 80 80" style="color:#16a34a">
<circle cx="40" cy="40" r="32" fill="currentColor" /></svg>
</body></html>''', encoding="utf-8")
        output = self.folder / "icons"
        self.shoot(output, "--mask")
        self.assertEqual((output / "page.png").read_bytes(), (output / "page-masked.png").read_bytes(),
                         "Masking text must preserve icons using currentColor")

    def test_record_preserves_final_hold(self):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("ffmpeg and ffprobe are required to check recording duration")
        output = self.folder / "hold"
        self.shoot(output, "--record", "--steps", "click #go; wait 300", "--hold", "2000")
        result = subprocess.run([
            "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json",
            str(output / "record.mp4"),
        ], capture_output=True, text=True, timeout=10, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGreaterEqual(float(json.loads(result.stdout)["format"]["duration"]), 2.0)

    def test_motion_probe(self):
        self.page.write_text('''<!doctype html><html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,"><style>
body{margin:0}.hero{height:1800px}.stage{position:sticky;top:0;height:800px;overflow:hidden}
#figure,#word{position:absolute;left:300px;width:400px;height:300px;background:#888}#word{top:400px;background:#444}
@keyframes rise{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
h1{animation:rise .5s ease-out both}#go{transition:transform .3s}#go.on{transform:translateX(40px)}
.reveal{height:600px;opacity:0;transition:opacity .3s}.reveal.in{opacity:1}
</style></head><body><section class="hero"><div class="stage"><div id="figure"></div><div id="word"></div></div></section>
<h1>Hi</h1><button id="go" onclick="this.classList.add('on')">Go</button>
<div style="height:1200px"></div><div class="reveal">Later</div>
<script>addEventListener('scroll',()=>{const p=Math.min(scrollY/1000,1);figure.style.transform=`scale(${1-p*.2})`;word.style.transform=`scale(${1+p*.25})`});
new IntersectionObserver(e=>e.forEach(x=>x.isIntersecting&&x.target.classList.add('in'))).observe(document.querySelector('.reveal'))</script>
</body></html>''', encoding="utf-8")
        output = self.folder / "motion"
        self.shoot(output, "--motion", "--size", "1280x800", "--steps", "click #go")
        probe = json.loads((output / "report.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(probe["issues"], [])
        self.assertTrue(all(probe["motion"][k]["elements"] for k in ("load", "steps", "hero", "scroll")))
        self.assertGreaterEqual(probe["motion"]["hero"]["layers"], 2)

        self.page.write_text('''<!doctype html><html><head><link rel="icon" href="data:,"></head>
<body><h1>Still</h1><div style="height:1600px"></div></body></html>''', encoding="utf-8")
        output = self.folder / "still"
        self.shoot(output, "--motion", "--size", "1280x800")
        issues = "\n".join(json.loads((output / "report.json").read_text(encoding="utf-8"))[0]["issues"])
        self.assertIn("首次进入：没有检测到动画", issues)
        self.assertIn("滚动：没有检测到", issues)

    def test_motion_skips_scroll_check_on_single_screen(self):
        self.page.write_text('''<!doctype html><html><head><link rel="icon" href="data:,"><style>
html,body{margin:0;height:100%;overflow:hidden}
@keyframes rise{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
h1{animation:rise .5s ease-out both}</style></head><body><h1>Game</h1></body></html>''', encoding="utf-8")
        output = self.folder / "single-screen"
        result = self.shoot(output, "--motion")
        probe = json.loads((output / "report.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(probe["issues"], [])
        self.assertFalse(probe["motion"]["scroll"]["scrollable"])
        self.assertIn("页面不滚动", result.stdout)

    def test_record_entry_captures_first_appearance(self):
        self.page.write_text('''<!doctype html><html><head><link rel="icon" href="data:,"><style>
body{margin:0;background:#fde68a}
@keyframes rise{from{opacity:0;transform:translateY(160px)}to{opacity:1;transform:none}}
h1{margin:40px;height:300px;background:#1e3a8a;animation:rise .3s ease-out both}</style></head>
<body><h1></h1></body></html>''', encoding="utf-8")
        # 出场 0.3 秒就结束：默认录屏开录时已经播完，只有 --entry 能录到它
        late = self.folder / "late"
        self.shoot(late, "--record", "--hold", "300")
        self.assertEqual((late / "motion-start.jpg").read_bytes(), (late / "motion-end.jpg").read_bytes())
        output = self.folder / "entry"
        self.shoot(output, "--record", "--entry", "--hold", "300")
        self.assert_artifacts(output, ("motion-start.jpg", "motion-mid.jpg", "motion-end.jpg"))
        self.assertNotEqual((output / "motion-start.jpg").read_bytes(), (output / "motion-end.jpg").read_bytes())

    def test_missing_favicon_is_not_reported_as_a_page_problem(self):
        self.page.write_text('<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>小样</title></head>'
                             '<body><h1 style="font-size:32px">没有图标的小样</h1></body></html>', encoding="utf-8")
        output = self.folder / "no-favicon"
        self.shoot(output, "--size", "1280x900")
        report = json.loads((output / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(report[0]["issues"], [])

    def test_reports_page_problems(self):
        self.page.write_text(self.page.read_text(encoding="utf-8").replace("</body>", '''
<div style="width:2000px">溢出</div><img src="missing.png">
<script>console.error('shoot-test-error'); throw new Error('shoot-test-exception');</script>
</body>'''), encoding="utf-8")
        for args in ((), ("--record", "--hold", "300")):
            with self.subTest(record=bool(args)):
                output = self.folder / ("problem-record" if args else "problem-shots")
                self.shoot(output, "--size", "1280x900", *args)
                report = json.loads((output / "report.json").read_text(encoding="utf-8"))
                issues = "\n".join(report[0]["issues"])
                for expected in ("shoot-test-error", "shoot-test-exception", "横向溢出", "图片没加载出来"):
                    self.assertIn(expected, issues)


    def test_lint_flags_default_patterns(self):
        self.page.write_text('''<!doctype html><html lang="zh"><head><meta charset="utf-8"><link rel="icon" href="data:,"><style>
body{margin:0;padding:40px;font:16px/1.7 sans-serif;color:#222;background:#fff}
.eyebrow{font-size:12px;letter-spacing:.12em;text-transform:uppercase;margin:0}
h1{font-size:48px;margin:0 0 24px;background:linear-gradient(90deg,#7c3aed,#06b6d4);background-clip:text;-webkit-background-clip:text;color:transparent}
.num{font-size:12px;margin:0}h2{font-size:28px;margin:4px 0 24px}
.card{border:1px solid #ddd;border-radius:16px;padding:24px;margin:16px 0}
.quote{border-left:4px solid #e11d48;padding:12px 16px}.low{color:#c8c8c8}
.dense{font-size:10px;line-height:1.2;width:600px}.ghost{opacity:0}
</style></head><body><p class="eyebrow">Smart Ledger</p><h1>让记账更简单</h1>
<p class="num">01 / 账户</p><h2>所有账户一目了然</h2>
<div class="card">外层<div class="card">里层卡片里有一些文字</div></div>
<div class="quote">好的工具让人忘记它的存在。</div><p class="low">很淡的说明文字，颜色几乎看不见。</p>
<p class="dense">这是一段很长的正文，用了很小的字号和很紧的行高，一行特别长，读的时候眼睛要跑很远才能换行，这是一段很长的正文，用了很小的字号和很紧的行高，一行特别长，读的时候眼睛要跑很远才能换行。</p>
<ul><li><span>🚀</span> 快</li><li><span>💰</span> 省</li></ul><div><span>WORKSPACE OVERVIEW</span> <span>CONTENT OBJECT</span></div>
<p class="ghost">这一段一直停在透明状态</p>
<p>这一页的中文足够多，用来判断这是中文界面。这一页的中文足够多，用来判断这是中文界面。这一页的中文足够多，用来判断这是中文界面。</p>
</body></html>''', encoding="utf-8")
        output = self.folder / "lint"
        result = self.shoot(output, "--size", "1440x900")
        entry = json.loads((output / "report.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(entry["issues"], [])
        rules = {item["rule"] for item in entry["lint"]}
        for rule in ("contrastLow", "smallText", "tightLeading", "stuck"):
            self.assertIn(rule, rules)
        for removed in ("eyebrow", "numbered", "gradientText", "sideStripe", "emojiIcon",
                        "englishLabel", "grayOnColor", "longMeasure", "headingSpacing", "sourceSplit"):
            self.assertNotIn(removed, rules)
        self.assertIn("可读性与渲染提示", result.stdout)

    def test_lint_spares_interaction_boundaries_attachments_and_empty_slots(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
body{margin:0}.outer{border-radius:12px;background:#eee;padding:12px;width:340px}
.box{border:1px solid #777;border-radius:8px;padding:8px;width:260px;min-height:56px;background:white}
.popup{position:absolute;top:0;left:420px}.fixed{position:fixed;top:90px;left:420px}
</style><form class="outer"><textarea></textarea>
<div class="box"><strong>draft.svg</strong><small>SVG · 1 KB</small><button>移除</button></div>
<div class="box"><strong>draft.svg</strong><small>正在读取</small><button>重试</button></div>
<div class="box popup">候选 <div class="box">选项</div></div>
<div class="box fixed">候选</div></form>
<div class="outer"><div class="box" role="listbox">候选</div><div class="box" role="menu">菜单</div>
<div class="box" role="dialog">对话</div><div class="box" role="tooltip">说明</div>
<div class="box" popover="manual" id="popover">弹层</div><div class="box"></div></div>
<script>popover.showPopover()</script>''', encoding='utf-8')
        output = self.folder / 'semantic-cards'
        self.shoot(output, '--size', 'desktop')
        hints = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['lint']
        self.assertNotIn('nestedCards', {h['rule'] for h in hints})

    def test_lint_allows_content_cards_inside_panels_and_editors(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
.outer{border-radius:12px;background:#eee;padding:12px;width:340px}
.box{border:1px solid #777;border-radius:8px;padding:8px;width:260px;min-height:56px}
</style><div class="outer" style="position:relative;height:100px"><div class="box" style="position:absolute;left:12px;top:12px">真正的内容卡片</div></div>
<form class="outer"><textarea></textarea><div class="box"><h3>另一个内容面板</h3><p>说明</p><button>操作</button></div></form>''', encoding='utf-8')
        output = self.folder / 'real-cards'
        self.shoot(output, '--size', 'desktop')
        hints = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['lint']
        self.assertNotIn('nestedCards', {h['rule'] for h in hints})

    def test_lint_requires_body_contrast_of_4_5(self):
        self.page.write_text('''<!doctype html><html><head><link rel="icon" href="data:,"><style>
body{margin:0;padding:40px;font:16px/1.6 sans-serif;color:#222;background:#fff}
body::before{content:"";position:absolute;left:0;top:0;width:12px;height:12px;background:#111}
.soft{color:#8a8a8a}
.low{color:#aaa}
.faint{color:#eee}
.faint-tiny{color:#eee;font-size:10px;line-height:1.2;width:280px}
.seg{position:relative;display:inline-block;padding:8px 16px}
.seg-pill{position:absolute;inset:0;background:#111;border-radius:8px}
.seg-label{position:relative;color:#fff}
.pseudo-seg{position:relative;display:inline-block;padding:8px 16px;color:#fff}
.pseudo-seg::before{content:"";position:absolute;inset:0;background:#111;border-radius:8px;z-index:-1}
</style></head><body>
<p class="soft">Secondary text at about 3.5 to 1 contrast is spared by the 3.0 floor.</p>
<p class="low">Body text at about 2.3 to 1 contrast still fails the 3.0 floor.</p>
<p class="faint">Body text at 1.16 to 1 on a plain white background must also be reported.</p>
<p class="faint-tiny">这是一段在白底上几乎看不见而且字号过小、行高过紧的多行中文正文，用来验证极低对比度不会跳过排版检查。</p>
<div class="seg"><span class="seg-pill"></span><span class="seg-label">Active Tab</span></div>
<div class="pseudo-seg">Pseudo Pill Tab</div>
</body></html>''', encoding="utf-8")
        output = self.folder / "soft"
        self.shoot(output, "--size", "1280x800")
        lint = {item["rule"]: item for item in json.loads((output / "report.json").read_text(encoding="utf-8"))[0]["lint"]}
        self.assertIn("contrastLow", lint)
        self.assertEqual(lint["contrastLow"]["count"], 3)
        self.assertIn("smallText", lint)
        self.assertIn("tightLeading", lint)

    def test_lint_spares_css_triangles_and_neutral_dividers(self):
        self.page.write_text('''<!doctype html><html><head><link rel="icon" href="data:,"><style>
body{margin:0;padding:40px;font:16px/1.6 sans-serif;color:#222}
.play{width:0;height:0;border-top:12px solid transparent;border-bottom:12px solid transparent;border-left:20px solid #e11d48}
aside{border-right:1px solid #ddd;height:200px;width:200px}
blockquote{border-left:4px solid #e11d48;padding:8px 16px;margin:16px 0}
nav a{display:block;position:relative;padding:8px 16px;width:120px}
nav a[aria-current="page"]{border-left:3px solid #2563eb}
nav a.active::before{content:"";position:absolute;left:0;top:4px;width:3px;height:32px;background:#2563eb}
@keyframes rise{from{opacity:0}to{opacity:1}}h1{animation:rise .6s ease-out both;font-size:40px;margin:48px 0 12px}
</style></head><body><span class="play"></span><aside>Sidebar</aside><blockquote>Quoted passage with semantic blockquote border.</blockquote>
<nav><a href="#a" aria-current="page">Overview</a><a href="#b" class="active">Settings</a><a href="#c">Billing</a></nav>
<p>Intro paragraph above the heading.</p>
<h1>Plain heading</h1><p>Body text that follows the heading closely.</p></body></html>''', encoding="utf-8")
        output = self.folder / "clean"
        self.shoot(output, "--size", "1280x800")
        self.assertEqual(json.loads((output / "report.json").read_text(encoding="utf-8"))[0]["lint"], [])

    def lint_fixture(self, markup, style='', size='1000x900', lang=''):
        lang_attr = f' lang="{lang}"' if lang else ''
        self.page.write_text(f'''<!doctype html><html{lang_attr}><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><style>
body{{margin:0;padding:24px;background:white;color:#111;font:16px/1.6 sans-serif}}
''' + style + '</style></head><body>' + markup + '</body></html>', encoding='utf-8')
        output = self.folder / 'lint-fixture'
        self.shoot(output, '--size', size)
        entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        return {item['rule']: item for item in entry['lint']}

    def test_lint_samples_first_text_rect_and_real_sibling_paint_order(self):
        hints = self.lint_fixture('''
<div class="narrow"><span id="escaped">Outside narrow parent</span></div>
<div class="stage"><div class="plate"></div><p id="wide" class="label">Bright label</p></div>
<div class="stage"><p id="low" class="label" style="color:#222">Dark label</p><div class="plate"></div></div>
<div class="stage"><div class="plate" style="background:rgba(0,0,0,.85)"></div><p class="label">Alpha plate</p></div>
<div class="stage"><div class="plate" style="z-index:2;background:rgba(255,255,255,.8)"></div>
<div class="plate"></div><p class="label" style="z-index:3;color:#111">Layer order</p></div>
''', '''
.narrow{position:relative;width:12px;height:48px;background:#111}
#escaped{position:absolute;left:80px;top:0;white-space:nowrap;color:#111}
.stage{position:relative;width:900px;height:60px;margin-top:12px}
.plate{position:absolute;left:0;top:0;width:260px;height:48px;background:#111;z-index:1}
.label{position:relative;z-index:2;margin:0;width:850px;color:white}
''')
        self.assertEqual(set(hints), {'contrastLow'})
        self.assertEqual(hints['contrastLow']['count'], 1)
        self.assertIn('p#low', hints['contrastLow']['examples'][0])

    def test_lint_unknown_media_and_gradients_stop_at_opaque_plates(self):
        image = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22400%22 height=%2260%22%3E%3Cpath fill=%22black%22 d=%22M0 0h400v60H0z%22/%3E%3C/svg%3E'
        media = [f"<img class='media' src='{image}'>", '<video class="media"></video>',
                 '<canvas class="media" width="400" height="60"></canvas>',
                 '<div class="media" style="background:linear-gradient(black,white)"></div>',
                 f"<div class='media' style='background-image:url(\"{image}\")'></div>",
                 f"<img class='media' style='width:100px;height:19px' src='{image}'>"]
        markup = ''.join('<div class="stage">' + item + '<p class="label">Unknown surface</p></div>' for item in media)
        markup += f'''<div class="stage"><img class="media" src='{image}'><div class="opaque"></div>
<p class="label" id="known-plate">Known white plate</p></div>
<div class="stage"><img class="media" style="left:200px;width:200px" src='{image}'>
<p class="label" id="media-away">Left text</p></div>'''
        hints = self.lint_fixture(markup, '''
.stage{position:relative;width:800px;height:85px}.media{position:absolute;left:0;top:0;width:400px;height:60px}
.opaque{position:absolute;inset:0;width:400px;height:60px;background:white;z-index:1}
.label{position:relative;z-index:2;margin:0;color:#eee}
''')
        self.assertEqual(set(hints), {'contrastLow'})
        self.assertEqual(hints['contrastLow']['count'], 2)
        self.assertIn('#known-plate', hints['contrastLow']['examples'][0])
        self.assertIn('#media-away', hints['contrastLow']['examples'][1])

    def test_lint_preserves_before_and_after_pseudo_plate_exemptions(self):
        hints = self.lint_fixture('''<div class="before">Before plate</div><div class="after">After plate</div>
<div class="before gradient">Unknown pseudo gradient</div>''', '''
.before,.after{position:relative;display:inline-block;padding:8px 16px;color:white}
.before::before,.after::after{content:"";position:absolute;inset:0;background:#111;border-radius:8px;z-index:-1}
.gradient{color:#aaa}.gradient::before{background:linear-gradient(black,#333)}
''')
        self.assertEqual(hints, {})

    def test_lint_small_text_covers_short_ui_labels_and_spares_exceptions(self):
        hints = self.lint_fixture('''
<nav><a class="tiny" id="nav">Home</a></nav><label class="tiny" id="label">Email</label>
<button class="tiny" id="button">Go</button><span class="tiny">AB</span><p class="tiny">Short body</p>
<code class="tiny">Code</code><table><tr><td class="tiny">Cell</td></tr></table>
<div style="transform:translateX(1px)"><span class="tiny">Translated</span></div>
<span style="font-size:10.99px">Below boundary</span><span style="font-size:11px">At boundary</span>
<span class="tiny">A<b style="font-size:16px">BC</b></span>
<sup class="tiny">12<span>Footnote</span></sup><sub class="tiny">12</sub>
<svg width="60" height="30"><text font-size="8" y="12">Vector</text></svg>
<div style="transform:scale(.5);transform-origin:top left"><span class="tiny">Thumbnail</span></div>
<div style="transform:scale(.5)"><div><span class="tiny">Nested thumbnail</span></div></div>
<span class="tiny" hidden>Hidden</span><span class="tiny" style="visibility:hidden">Hidden</span>
<span class="tiny" style="opacity:0">AB</span><span class="tiny" aria-hidden="true">Hidden</span>
''', '.tiny{font-size:10px;line-height:1;color:#111}')
        self.assertEqual(set(hints), {'smallText'})
        self.assertEqual(hints['smallText']['label'], '文字小于 11px')
        self.assertEqual(hints['smallText']['count'], 9)
        self.assertEqual(len(hints['smallText']['examples']), 3)
        for example, expected in zip(hints['smallText']['examples'], ['a#nav', 'label#label', 'button#button']):
            self.assertIn(expected, example)

    def test_lint_skips_zero_font_icon_buttons_and_empty_text_ranges(self):
        hints = self.lint_fixture('''
<button class="icon">Suggest a tool<svg width="24" height="24"><path d="M2 12h20" stroke="black"/></svg></button>
<button class="empty-range">\u200b\u200b<svg width="24" height="24"></svg></button>
<span style="font-size:0;padding:16px;color:#eee">Hidden label</span>
<input style="font-size:0" value="Hidden value"><textarea style="font-size:0">Hidden value</textarea>
<span id="tiny" style="font-size:10px">Visible small label</span><p id="low" style="color:#eee">Visible low contrast</p>
''', '''
button{padding:16px;background:white;color:#eee}.empty-range{font-size:10px}
@media(max-width:600px){.icon{font-size:0}}
''', size='390x844')
        self.assertEqual(set(hints), {'smallText', 'contrastLow'})
        self.assertEqual(hints['smallText']['count'], 1)
        self.assertIn('#tiny', hints['smallText']['examples'][0])
        self.assertEqual(hints['contrastLow']['count'], 1)
        self.assertIn('#low', hints['contrastLow']['examples'][0])

    def test_lint_samples_offscreen_ancestors_only_where_the_point_is_covered(self):
        hints = self.lint_fixture('''
<p id="above" style="color:#aaa">Low contrast near the top</p>
<p id="below" class="offscreen" style="top:1200px;color:#aaa">Low contrast below the fold</p>
<div class="track"><span>Outside four pixel track</span></div>
<div class="offscreen" style="top:1400px;background:rgba(0,0,0,.85);color:white">Readable translucent plate</div>
<div class="offscreen" style="top:1500px;background:linear-gradient(black,white);color:#aaa">Unknown gradient</div>
<div class="offscreen" style="top:1600px;background-image:url(data:image/svg+xml,%3Csvg/%3E);color:#aaa">Unknown image</div>
<input id="control" class="offscreen" style="top:1700px;background:white;color:#aaa" value="Offscreen control">
''', '''
body{min-height:2100px}.offscreen{position:absolute;left:24px;width:400px;height:40px;margin:0}
.track{position:absolute;left:24px;top:1300px;width:4px;height:40px;background:#111}
.track span{position:absolute;left:24px;white-space:nowrap;color:#111}
''')
        self.assertEqual(set(hints), {'contrastLow'})
        self.assertEqual(hints['contrastLow']['count'], 3)
        for example, expected in zip(hints['contrastLow']['examples'], ['#above', '#below', '#control']):
            self.assertIn(expected, example)
        # After scrolling, the first two samples have cy < 0. Neither scrolling
        # nor the fallback may erase their contrast warnings or use the narrow track.
        output = self.folder / 'scrolled-lint'
        self.shoot(output, '--size', '1000x900', '--steps', 'scroll 1800')
        scrolled = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['lint']
        self.assertEqual(scrolled, list(hints.values()))

    def test_lint_offscreen_fallback_spares_clipped_scroll_container_content(self):
        markup = ''
        for top in (50, 1100):
            for index, overflow in enumerate(('hidden', 'clip', 'scroll', 'auto')):
                markup += f'''<div class="frame" style="top:{top + index * 100}px;overflow:{overflow}">
<span style="top:80px">Clipped vertically</span><span style="left:500px">Clipped horizontally</span></div>'''
        markup += '<div class="frame" style="top:1700px;overflow:auto"><span id="inside">Visible inside scroller</span></div>'
        markup += '<p style="position:absolute;top:1850px;width:4px;height:40px;overflow:hidden;white-space:nowrap;color:#eee">Clipped by own text box</p>'
        hints = self.lint_fixture(markup, '''
body{min-height:2000px}.frame{position:absolute;left:24px;width:400px;height:40px}
.frame span{position:absolute;left:0;top:0;white-space:nowrap;color:#eee}
''')
        self.assertEqual(set(hints), {'contrastLow'})
        self.assertEqual(hints['contrastLow']['count'], 1)
        self.assertIn('#inside', hints['contrastLow']['examples'][0])

    def test_lint_tight_leading_only_counts_long_multiline_body(self):
        zh = '测' * 30
        en = 'word ' * 11 + 'words'  # Exactly 60 characters.
        self.assertEqual(len(en), 60)
        markup = f'''<p id="zh" class="dense">{zh}</p><p id="en" class="dense">{en}</p>
<p class="dense">{zh[:-1]}</p><p class="dense">{en[:-1]}</p>
<p style="line-height:1">{zh}</p><p style="line-height:1">{en}</p>
<p class="dense" style="line-height:1.4">{zh}</p><p class="dense" style="line-height:1.3">{en}</p>'''
        markup += ''.join(f'<{tag} class="dense">{zh}</{tag}>' for tag in ('code', 'pre', 'nav', 'button', 'label', 'figcaption', 'kbd'))
        hints = self.lint_fixture(markup, '.dense{display:block;width:85px;font-size:16px;line-height:1;margin:0}')
        self.assertEqual(set(hints), {'tightLeading'})
        self.assertEqual(hints['tightLeading']['count'], 2)
        self.assertIn('p#zh', hints['tightLeading']['examples'][0])
        self.assertIn('p#en', hints['tightLeading']['examples'][1])

    def test_lint_enabled_text_controls_values_placeholders_and_small_fonts(self):
        excluded = ('hidden', 'checkbox', 'radio', 'range', 'color', 'file', 'button', 'submit', 'reset', 'image')
        markup = '''<input class="tiny" value="Tiny"><textarea class="tiny">Tiny</textarea>
<select class="tiny"><option>Choice</option></select><input class="tiny">
<input id="low-value" value="x" class="low"><textarea id="low-placeholder" placeholder="Draft"></textarea>
<input id="low-opacity" placeholder="Search"><select class="low"><option>Selected</option></select>
<div style="opacity:.2"><input value="Faded"></div><input style="font-size:26px;color:#999" value="Large">
<input class="low" value="Readonly" readonly>
<input value="Visible value" placeholder="Ignored" id="filled"><input placeholder="Good placeholder" id="good-placeholder">
<input class="low"><textarea class="low" placeholder="   "></textarea><select><option value="">Choose</option></select>
<input class="tiny low" value="Disabled" disabled><textarea class="tiny low" disabled>Disabled</textarea>
<select class="tiny low" disabled><option>Disabled</option></select>
<fieldset disabled><input class="tiny low" value="Disabled fieldset"></fieldset>
<div aria-disabled="true"><input class="tiny low" value="ARIA disabled"></div>
<input class="tiny low" value="Invisible" style="visibility:hidden">
<input class="tiny low" value="Invisible" style="opacity:0">
<div class="stage"><div class="plate"></div><input value="Bright on sibling" style="color:white"></div>
<div class="stage"><div class="plate"></div><input value="Dark on sibling" style="color:#222"></div>
<input value="Unknown gradient" style="color:#eee;background:linear-gradient(white,black)">'''
        markup += ''.join(f'<input type="{kind}" class="tiny low"' + (' src="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\'/%3E"' if kind == 'image' else '') + '>' for kind in excluded)
        hints = self.lint_fixture(markup, '''
input,textarea,select{font:16px/1.6 sans-serif;background:white;color:#111;border:1px solid #333}
.tiny{font-size:10px}.low{color:#aaa}
#low-placeholder::placeholder{color:#aaa;opacity:1}#low-opacity::placeholder{color:#111;opacity:.15}
#filled::placeholder{color:#eee;opacity:1}#good-placeholder{color:#eee}#good-placeholder::placeholder{color:#111;opacity:1}
.stage{position:relative;width:400px;height:50px}.plate{position:absolute;inset:0;background:#111}
.stage input{position:relative;z-index:1;background:transparent}
''')
        self.assertEqual(set(hints), {'smallText', 'contrastLow'})
        self.assertEqual(hints['smallText']['count'], 4)
        self.assertEqual(hints['contrastLow']['count'], 8)
        for example, expected in zip(hints['contrastLow']['examples'], ['#low-value', '#low-placeholder', '#low-opacity']):
            self.assertIn(expected, example)

    def test_lint_small_text_and_placeholders_need_4_5_contrast(self):
        hints = self.lint_fixture("""
<p id="small-soft" style="font-size:12px;color:#8a8a8a">Small secondary text at 3.45 to 1</p>
<p id="edge-soft" style="font-size:14px;color:#8a8a8a">Fourteen pixel text keeps the 3.0 floor</p>
<p id="body-soft" style="color:#8a8a8a">Body secondary text keeps the 3.0 floor</p>
<p id="small-ok" style="font-size:12px;color:#666">Small text at 5.7 to 1 passes</p>
<input id="placeholder" placeholder="Search tools"><input id="value" value="Typed value" style="color:#8a8a8a">
<input id="placeholder-ok" placeholder="Readable hint" class="ok">
""", """
input{font:16px/1.6 sans-serif;background:white;color:#111;border:1px solid #333}
input::placeholder{color:#8a8a8a;opacity:1}input.ok::placeholder{color:#666}
""")
        self.assertEqual(set(hints), {'contrastLow'})
        self.assertEqual(hints['contrastLow']['count'], 2)
        self.assertIn('4.5:1', hints['contrastLow']['label'])
        for example, expected in zip(hints['contrastLow']['examples'], ['#small-soft', '#placeholder']):
            self.assertIn(expected, example)

    def test_lint_flags_small_text_controls_on_phone_viewports_only(self):
        markup = """
<input id="small" value="Fourteen" style="font-size:14px"><textarea id="fine">Sixteen</textarea>
<select id="pick" style="font-size:13px"><option>One</option></select>
<input id="off" value="Disabled" style="font-size:12px" disabled><input type="checkbox" style="font-size:12px">
<button style="font-size:14px">Fourteen pixel button</button>
"""
        style = 'input,textarea,select,button{font:16px/1.6 sans-serif;background:white;color:#111;border:1px solid #333}'
        hints = self.lint_fixture(markup, style, size='390x844')
        self.assertEqual(set(hints), {'inputZoom'})
        self.assertEqual(hints['inputZoom']['count'], 2)
        for example, expected in zip(hints['inputZoom']['examples'], ['input#small', 'select#pick']):
            self.assertIn(expected, example)
        self.assertEqual(self.lint_fixture(markup, style), {})

    def test_lint_flags_dialog_actions_that_need_scrolling(self):
        style = """
dialog{position:fixed;inset:0;margin:0;padding:16px;border:0;width:auto;height:auto;max-width:none;max-height:none;overflow:auto;background:white}
.body{height:1400px}.sheet{position:fixed;inset:0;display:flex;flex-direction:column;background:white}
.sheet .scroll{flex:1;overflow:auto}.sheet footer{padding:12px}
input,button{font:16px/1.6 sans-serif;background:white;color:#111;border:1px solid #333}
"""
        hints = self.lint_fixture("""<dialog open><form><input value="Name"><div class="body">Long form</div>
<button type="button">Cancel</button><button type="submit" id="save">Save tool</button></form></dialog>""", style, size='390x844')
        self.assertEqual(set(hints), {'dialogActions'})
        self.assertEqual(hints['dialogActions']['count'], 1)
        self.assertIn('button#save', hints['dialogActions']['examples'][0])
        # Clipped by the dialog's own scroller even though the point is inside the viewport.
        hints = self.lint_fixture("""<div role="dialog" style="position:fixed;left:0;top:0;width:360px;height:300px;overflow:auto;background:white">
<input value="Name"><div class="body">Long form</div><button id="hidden-save">Save</button></div>""", style, size='390x844')
        self.assertEqual(set(hints), {'dialogActions'})
        self.assertIn('#hidden-save', hints['dialogActions']['examples'][0])
        # Actions kept in a fixed footer stay reachable; dialogs without form controls and closed dialogs are spared.
        hints = self.lint_fixture("""<div role="dialog" class="sheet"><div class="scroll"><input value="Name"><div class="body">Long form</div>
<button type="button">Add another row</button></div><footer><button type="submit">Save tool</button></footer></div>
<div role="dialog" style="position:fixed;right:0;bottom:0;width:10px;height:10px;overflow:hidden"><div class="body">Notes</div><button>Close</button></div>
<dialog><form><input value="Closed"><div class="body">Closed</div><button type="submit">Save</button></form></dialog>""", style, size='390x844')
        self.assertEqual(hints, {})

    def test_lint_flags_boxed_grouping_and_spares_fields_tables_and_floating_panels(self):
        style = """
.card{border:1px solid #d5d8ca;border-radius:12px;padding:12px;margin:10px 0;width:600px;min-height:60px}
.chip{display:inline-block;border:1px solid #ccc;border-radius:6px;padding:6px 10px;margin-right:6px;min-height:24px}
.plain{padding:12px;margin:10px 0;width:600px;min-height:60px;background:#f4f3ee}
input,textarea{font:16px/1.6 sans-serif;border:1px solid #333;width:300px;height:30px;display:block;margin:6px 0}
table{border-collapse:collapse;font-variant-numeric:tabular-nums}td{border:1px solid #999;padding:8px;width:140px;height:30px}
.float{position:absolute;top:10px;right:10px;border:1px solid #333;width:200px;height:80px}
"""
        hints = self.lint_fixture("""
<section class="card">Saved so far 3,230</section><section class="card">This week 270</section>
<section class="card">Recent weeks<span class="chip">W25</span><span class="chip">W26</span><span class="chip">W27</span></section>
<section class="card">Milestones</section>""", style, size='1000x900')
        self.assertEqual(set(hints), {'boxedGroups'})
        self.assertEqual(hints['boxedGroups']['count'], 2)
        notes = ' '.join(hints['boxedGroups']['examples'])
        self.assertIn('首屏 4 块各自加框', notes)
        self.assertIn('框里又有 3 个加框的块', notes)
        # Grouped by spacing and tint, fields inside one card, a bordered table, a floating panel, and a 0px Swiss hairline grid are spared.
        hints = self.lint_fixture("""
<section class="plain">Saved so far</section><section class="plain">This week</section><section class="plain">Recent</section>
<form class="card">Contact<input value="Name"><textarea>Note</textarea></form>
<section class="card">Ledger<table><tr><td>Week 1</td><td>10</td></tr><tr><td>Week 2</td><td>20</td></tr></table></section>
<div style="border-top:1px solid #d5d8ca;border-right:1px solid #d5d8ca;padding:12px;width:240px;min-height:60px">Swiss row A</div>
<div style="border-top:1px solid #d5d8ca;border-right:1px solid #d5d8ca;padding:12px;width:240px;min-height:60px">Swiss row B</div>
<div style="border-top:1px solid #d5d8ca;padding:12px;width:240px;min-height:60px">Swiss row C</div>
<div class="float">Floating summary</div>""", style, size='1000x900')
        self.assertEqual(hints, {})
        # A 3-card bordered row (even with light rgba borders) is flagged under Surfaces over Borders.
        hints = self.lint_fixture("""
<section style="border:1px solid rgba(0,0,0,0.09);padding:12px;width:280px;min-height:60px">Metric A</section>
<section style="border:1px solid rgba(0,0,0,0.09);padding:12px;width:280px;min-height:60px">Metric B</section>
<section style="border:1px solid rgba(0,0,0,0.09);padding:12px;width:280px;min-height:60px">Metric C</section>""", style, size='1000x900')
        self.assertEqual(set(hints), {'boxedGroups'})
        self.assertIn('首屏 3 块各自加框', ' '.join(hints['boxedGroups']['examples']))
        # Static shadow-boxed cards and faux-border ring shadows (0 0 0 1px) are flagged; floating panels, buttons, and a single hero control glow are spared.
        hints = self.lint_fixture("""
<section style="box-shadow:0 4px 16px rgba(0,0,0,0.08);padding:12px;width:280px;min-height:60px">Shadow A</section>
<section style="box-shadow:0 4px 16px rgba(0,0,0,0.08);padding:12px;width:280px;min-height:60px">Shadow B</section>
<section style="box-shadow:0 0 0 1px rgba(0,0,0,0.10);padding:12px;width:280px;min-height:60px">Ring C</section>""", style, size='1000x900')
        self.assertEqual(set(hints), {'boxedGroups'})
        self.assertIn('首屏 3 块各自加框或静态阴影', ' '.join(hints['boxedGroups']['examples']))
        hints = self.lint_fixture("""
<div style="box-shadow:0 12px 36px rgba(255,190,90,0.18);width:220px;height:220px;border-radius:50%;padding:24px">72%</div>
<button style="box-shadow:0 2px 8px rgba(0,0,0,0.12);width:160px;height:52px">Action 1</button>
<button style="box-shadow:0 2px 8px rgba(0,0,0,0.12);width:160px;height:52px">Action 2</button>
<button style="box-shadow:0 2px 8px rgba(0,0,0,0.12);width:160px;height:52px">Action 3</button>
<div class="float" style="box-shadow:0 8px 24px rgba(0,0,0,0.15)">Floating menu</div>""", style, size='1000x900')
        self.assertEqual(hints, {})
        # Compact single-control form field wrappers, ARIA textboxes/comboboxes, and ARIA grids are spared.
        hints = self.lint_fixture("""
<label style="display:flex;align-items:center;gap:8px;border:1px solid #d5d8ca;width:280px;height:52px;padding:0 12px">Email<input value="a@b.c"></label>
<div style="display:flex;align-items:center;gap:8px;border:1px solid #d5d8ca;width:280px;height:52px;padding:0 12px"><span>https://</span><input value="example.com"></div>
<div role="combobox" style="border:1px solid #d5d8ca;width:280px;height:52px;padding:12px">Tokyo</div>
<div role="grid"><div style="border:1px solid #d5d8ca;width:200px;height:52px;padding:12px">Grid cell 1</div><div style="border:1px solid #d5d8ca;width:200px;height:52px;padding:12px">Grid cell 2</div><div style="border:1px solid #d5d8ca;width:200px;height:52px;padding:12px">Grid cell 3</div></div>""", style, size='1000x900')
        self.assertEqual(hints, {})
        # Below-the-fold boxed clusters on multi-screen pages and 0.5px ring shadows are flagged.
        hints = self.lint_fixture("""
<section style="height:1050px">Clean unboxed hero</section>
<section style="box-shadow:0 0 0 0.5px rgba(0,0,0,0.15);padding:12px;width:280px;min-height:60px">Section A</section>
<section style="border:1px solid rgba(0,0,0,0.12);padding:12px;width:280px;min-height:60px">Section B</section>
<section style="border:1px solid rgba(0,0,0,0.12);padding:12px;width:280px;min-height:60px">Section C</section>""", style, size='1000x900')
        self.assertEqual(set(hints), {'boxedGroups'})
        self.assertIn('同屏 3 块各自加框或静态阴影', ' '.join(hints['boxedGroups']['examples']))

    def test_lint_ai_status_slop_flags_dot_text_repeated_status_and_spares_exemptions(self):
        style = """
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#15803d;margin-right:6px}
.pseudo-dot{color:#0369a1;display:inline-flex;align-items:center;gap:6px}
.pseudo-dot::before{content:"";width:7px;height:7px;border-radius:50%;background:#0369a1}
.pill{display:inline-block;padding:3px 10px;border-radius:999px;background:#dcfce7;color:#166534;font-size:13px}
"""
        # Positive 1: leading bullet + green text, dot span + green text, pseudo dot + amber text.
        hints = self.lint_fixture("""
<span id="bullet" style="color:#15803d">• 赏味第 11 天</span>
<span id="child-dot" style="color:#15803d"><span class="dot"></span>运行中</span>
<span id="pseudo" class="pseudo-dot">养豆第 4 天</span>""", style)
        self.assertEqual(set(hints), {'aiStatusSlop'})
        self.assertEqual(hints['aiStatusSlop']['count'], 3)
        # Positive 2: repeated colored status pills in a table and duplicate status word in row subtitle.
        hints = self.lint_fixture("""
<table><tbody>
  <tr><td>Cursor Pro<div>开发工具 · 运行中</div></td><td><span class="pill">运行中</span></td></tr>
  <tr><td>Linear<div>项目管理</div></td><td><span class="pill">运行中</span></td></tr>
  <tr><td>Figma<div>设计协作</div></td><td><span class="pill">运行中</span></td></tr>
</tbody></table>""", style)
        self.assertEqual(set(hints), {'aiStatusSlop'})
        # Negative: single red form alert, leaflet map marker, chart legend, neutral gray dot, logo, button.
        hints = self.lint_fixture("""
<header><a class="logo" href="#" style="color:#15803d">• Brand</a></header>
<p style="color:#b91c1c">• 请输入有效邮箱</p>
<div class="leaflet-container"><span style="color:#15803d">• 营地坐标</span></div>
<div class="chart-legend"><span style="color:#15803d">• 收入</span><span style="color:#b45309">• 支出</span></div>
        <span style="color:#555">• 已归档</span>
        <button style="background:white;color:#14532d;font-size:15px">• 立即运行</button>""", style)
        self.assertEqual(hints, {})
        self.assertEqual(self.lint_fixture('<p style="color:#b45309">• 即将到期</p>'), {})
        # Negative 2: dark slate/gray neutral inks (#111827, #0F172A) repeated across rows and same-row currency columns (¥68 / 月) are spared.
        hints = self.lint_fixture("""
<table><tbody>
  <tr><td>Notion</td><td style="color:#111827">使用中</td><td style="color:#15803d">¥68 / 月</td><td style="color:#15803d">¥68 / 月</td></tr>
  <tr><td>Linear</td><td style="color:#0F172A">使用中</td><td style="color:#0F172A">¥68.00</td><td style="color:#0F172A">¥68.00</td></tr>
  <tr><td>Figma</td><td style="color:#111827">使用中</td><td style="color:#0F172A">¥98 / 月</td><td style="color:#0F172A">¥98 / 月</td></tr>
</tbody></table>""", style)
        self.assertEqual(hints, {})
        # Positive 3: repeated amber/yellow status pills (hue 20°-60°) and >=3 repeated true-red alert pills are flagged; 1-2 red alert pills stay exempt.
        warn_style = ".amber{display:inline-block;padding:3px 10px;border-radius:999px;background:#fef3c7;color:#92400e;font-size:13px}.red{display:inline-block;padding:3px 10px;border-radius:999px;background:#fee2e2;color:#b91c1c;font-size:13px}"
        hints = self.lint_fixture("""
<table><tbody>
  <tr><td>Acme</td><td><span class="amber">Past Due</span></td></tr>
  <tr><td>Globex</td><td><span class="amber">Past Due</span></td></tr>
  <tr><td>Initech</td><td><span class="amber">Past Due</span></td></tr>
</tbody></table>""", warn_style)
        self.assertEqual(set(hints), {'aiStatusSlop'})
        hints = self.lint_fixture("""
<div><span class="red">Failed</span></div>
<div><span class="red">Failed</span></div>
<div><span class="red">Failed</span></div>""", warn_style)
        self.assertEqual(set(hints), {'aiStatusSlop'})
        self.assertIn('同屏重复告警胶囊「Failed」3 处', ' '.join(hints['aiStatusSlop']['examples']))
        hints = self.lint_fixture("""
<div><span class="red">Failed</span></div>
<div><span class="red">Failed</span></div>""", warn_style)
        self.assertEqual(hints, {})

    def test_lint_filled_card_wall_flags_gray_canvas_white_cards_and_spares_few_tint_panels(self):
        # Positive: gray canvas (#F5F6F8) with 4+ borderless, shadowless white rounded cards.
        style = "body{background:#f5f6f8;margin:0;padding:24px}.grid{display:grid;grid-template-columns:repeat(2,280px);gap:16px}.tile{background:#ffffff;border-radius:10px;padding:16px;min-height:80px}"
        hints = self.lint_fixture("""
<div class="grid">
  <div class="tile">MRR $41,200</div>
  <div class="tile">Net Cashflow $18,400</div>
  <div class="tile">Overdue $4,900</div>
  <div class="tile">Runway 19 mo</div>
</div>""", style, size='1000x900')
        self.assertEqual(set(hints), {'filledCardWall'})
        self.assertIn('首屏 4 张独立填充卡片', ' '.join(hints['filledCardWall']['examples']))
        # Negative: pure white canvas with 2 light-tinted focal panels (e.g., 2 charts) stays clean.
        good_style = "body{background:#ffffff;margin:0;padding:24px}.panels{display:grid;grid-template-columns:repeat(2,360px);gap:24px}.panel{background:#f7f8fa;border-radius:10px;padding:16px;min-height:140px}"
        hints = self.lint_fixture("""
<div class="panels">
  <div class="panel">Revenue Trend</div>
  <div class="panel">Cashflow Mix</div>
</div>""", good_style, size='1000x900')
        self.assertEqual(hints, {})

    def test_lint_chunky_sliders_flags_thick_tracks_and_spares_thin_rings_and_waveforms(self):
        style = """
.thick-range{width:220px;height:10px;-webkit-appearance:none;appearance:none;background:#cbd5e1;border-radius:999px}
.thin-range{width:220px;-webkit-appearance:none;appearance:none;background:transparent}
.thin-range::-webkit-slider-runnable-track{height:3px;background:#cbd5e1;border-radius:999px}
.aria-thick{width:220px;height:20px;display:flex;align-items:center}
.aria-thick .track{width:100%;height:12px;background:#94a3b8}
.aria-thin{width:220px;height:20px;display:flex;align-items:center}
.aria-thin .track{width:100%;height:3px;background:#94a3b8}
"""
        hints = self.lint_fixture("""
<input id="r1" type="range" class="thick-range">
<div id="s1" role="slider" class="aria-thick"><div class="track"></div></div>
<progress id="p1" value="50" max="100" style="width:200px;height:10px"></progress>""", style)
        self.assertEqual(set(hints), {'chunkySliders'})
        self.assertEqual(hints['chunkySliders']['count'], 3)
        # Negative: 3px track, circular SVG progress ring, audio waveform spectrum, video timeline.
        hints = self.lint_fixture("""
<input type="range" class="thin-range">
<div role="slider" class="aria-thin"><div class="track"></div></div>
<div role="progressbar" style="width:120px;height:120px"><svg width="120" height="120"><circle cx="60" cy="60" r="50" fill="none" stroke="#111" stroke-width="4"/></svg></div>
<div role="progressbar" style="display:flex;gap:4px;width:160px;height:36px">
  <span style="width:6px;height:12px;background:#111"></span><span style="width:6px;height:24px;background:#111"></span>
  <span style="width:6px;height:18px;background:#111"></span><span style="width:6px;height:30px;background:#111"></span>
  <span style="width:6px;height:14px;background:#111"></span>
</div>
<div role="slider" style="width:320px;height:56px;display:flex;gap:4px">
  <div class="clip" style="width:90px;height:48px;background:#ddd"></div>
  <div class="clip" style="width:90px;height:48px;background:#ddd"></div>
  <div class="clip" style="width:90px;height:48px;background:#ddd"></div>
</div>""", style)
        self.assertEqual(hints, {})

    def test_lint_heavy_display_num_flags_bold_metrics_and_spares_light_and_headings(self):
        hints = self.lint_fixture("""
<div id="m1" style="font-size:48px;font-weight:700">72%</div>
<div id="m2" style="font-size:28px;font-weight:600">¥3,230</div>
<div id="m3" style="font-size:24px;font-weight:600">11天</div>""")
        self.assertEqual(set(hints), {'heavyDisplayNum'})
        self.assertEqual(hints['heavyDisplayNum']['count'], 3)
        hints = self.lint_fixture("""
<header><a class="logo" href="#" style="font-size:40px;font-weight:700">360</a></header>
<div style="font-size:48px;font-weight:300">72%</div>
<div style="font-size:28px;font-weight:400">¥3,230</div>
<h1 style="font-size:48px;font-weight:500">3 分钟打造官网</h1>
<h2 style="font-size:44px;font-weight:600">Build 10x Faster</h2>
<div style="font-size:24px;font-weight:400">72%</div>
<button style="font-size:40px;font-weight:700">99</button>""")
        self.assertEqual(hints, {})

    def test_lint_heavy_weight_overuse_flags_dense_bold_and_spares_poster_headings_and_clean_hierarchy(self):
        # Positive 1: >= 35% of visible non-heading/non-button text (by char count) use font-weight >= 600.
        dense_bold = """
<ul style="list-style:none;padding:0;margin:0">
  <li style="font-size:15px;font-weight:600">咖啡豆入库登记与批次核验</li>
  <li style="font-size:15px;font-weight:600">烘焙日期核对与风味曲线归档</li>
  <li style="font-size:15px;font-weight:600">手冲水温校准与萃取参数记录</li>
  <li style="font-size:15px;font-weight:600">余量提醒设置与自动补货规则</li>
  <li style="font-size:15px;font-weight:400">埃塞俄比亚 耶加雪菲</li>
  <li style="font-size:15px;font-weight:400">水洗处理 浅度烘焙</li>
  <li style="font-size:15px;font-weight:400">风味：柑橘与白花</li>
  <li style="font-size:15px;font-weight:400">建议研磨度中细</li>
  <li style="font-size:15px;font-weight:400">粉水比 1:15</li>
  <li style="font-size:15px;font-weight:400">总萃取时间 2 分 10 秒</li>
</ul>"""
        hints = self.lint_fixture(dense_bold)
        self.assertEqual(set(hints), {'heavyWeightOveruse'})

        # Negative: bold poster H1/H2 + clean 400 body + 300 large metric + 600 button/CTA/th/logo.
        clean = """
<header>
  <a class="logo" href="#" style="font-size:24px;font-weight:700">溪流账本</a>
  <a href="#" style="font-size:14px;font-weight:600">概览</a>
</header>
<h1 style="font-size:36px;font-weight:700">本月收支概览</h1>
<h2 style="font-size:24px;font-weight:600">核心指标</h2>
<div style="font-size:36px;font-weight:300">¥31,216</div>
<table style="font-variant-numeric:tabular-nums">
  <thead><tr><th style="font-size:13px;font-weight:600">类目</th><th style="font-size:13px;font-weight:600">金额</th></tr></thead>
  <tbody>
    <tr><td style="font-size:14px;font-weight:400">日常餐饮</td><td style="font-size:14px;font-weight:400">¥784</td></tr>
    <tr><td style="font-size:14px;font-weight:400">交通出行</td><td style="font-size:14px;font-weight:400">¥320</td></tr>
    <tr><td style="font-size:14px;font-weight:400">咖啡豆仓</td><td style="font-size:14px;font-weight:400">¥180</td></tr>
    <tr><td style="font-size:14px;font-weight:400">图书订阅</td><td style="font-size:14px;font-weight:400">¥96</td></tr>
  </tbody>
</table>
<button style="font-size:14px;font-weight:600">记一笔</button>
<a class="btn" href="#" style="font-size:14px;font-weight:600;background:#141413;color:#fff">导出报表</a>"""
        self.assertEqual(self.lint_fixture(clean), {})

        # Negative 2: 60% Medium (500) is spared (< 75% threshold) for crisp Medium sans-serif UIs.
        medium_ok = """
<ul style="list-style:none;padding:0;margin:0">
  <li style="font-size:15px;font-weight:500">工作区概览</li>
  <li style="font-size:15px;font-weight:500">最近运行</li>
  <li style="font-size:15px;font-weight:500">成员权限</li>
  <li style="font-size:15px;font-weight:500">审计日志</li>
  <li style="font-size:15px;font-weight:500">密钥管理</li>
  <li style="font-size:15px;font-weight:500">计费明细</li>
  <li style="font-size:15px;font-weight:400">2 分钟前同步</li>
  <li style="font-size:15px;font-weight:400">东京节点在线</li>
  <li style="font-size:15px;font-weight:400">3 名成员活跃</li>
  <li style="font-size:15px;font-weight:400">本月配额充足</li>
</ul>"""
        self.assertEqual(self.lint_fixture(medium_ok), {})

        # Positive 2: >= 75% Medium (500) by char count is flagged.
        medium_overuse = """
<ul style="list-style:none;padding:0;margin:0">
  <li style="font-size:15px;font-weight:500">工作区概览与团队动态</li>
  <li style="font-size:15px;font-weight:500">最近运行记录与耗时</li>
  <li style="font-size:15px;font-weight:500">成员权限与角色分组</li>
  <li style="font-size:15px;font-weight:500">审计日志与操作追踪</li>
  <li style="font-size:15px;font-weight:500">密钥管理与轮换策略</li>
  <li style="font-size:15px;font-weight:500">计费明细与用量统计</li>
  <li style="font-size:15px;font-weight:500">Webhook 事件订阅</li>
  <li style="font-size:15px;font-weight:500">环境变量与部署配置</li>
  <li style="font-size:15px;font-weight:400">已同步</li>
  <li style="font-size:15px;font-weight:400">节点在线</li>
</ul>"""
        self.assertEqual(set(self.lint_fixture(medium_overuse)), {'heavyWeightOveruse'})

    def test_lint_mobile_chrome_bloat_flags_nav_header_and_quick_grid_on_phone_only(self):
        style = """
body{padding:0}
header.tall{height:112px;padding:12px 16px;box-sizing:border-box}
header.tall .row{height:36px;display:flex;align-items:center}
.quick{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:16px}
.qcard{height:90px;padding:12px;background:#f4f4f5;box-sizing:border-box}
nav.bnav{position:fixed;left:0;right:0;bottom:0;height:60px;display:flex;justify-content:space-around;align-items:center;background:#fff}
"""
        bloated = """
<div class="quick">
  <a class="qcard" href="#"><svg width="18" height="18"><rect width="18" height="18"/></svg><div>场景一</div><div>柔光</div></a>
  <a class="qcard" href="#"><svg width="18" height="18"><rect width="18" height="18"/></svg><div>场景二</div><div>暖光</div></a>
  <a class="qcard" href="#"><svg width="18" height="18"><rect width="18" height="18"/></svg><div>场景三</div><div>夜灯</div></a>
  <a class="qcard" href="#"><svg width="18" height="18"><rect width="18" height="18"/></svg><div>场景四</div><div>阅读</div></a>
</div>
<nav class="bnav"><a href="#">首页</a><a href="#">探索</a><a href="#">清单</a><a href="#">消息</a><a href="#">发现</a><a href="#">我的</a></nav>"""
        hints = self.lint_fixture(bloated, style, size='390x844')
        self.assertEqual(set(hints), {'mobileChromeBloat'})
        self.assertEqual(hints['mobileChromeBloat']['count'], 2)
        # Desktop viewport must not trigger mobileChromeBloat.
        self.assertNotIn('mobileChromeBloat', self.lint_fixture(bloated, style, size='1280x800'))
        # Clean mobile chrome + 2-column product feed with large images must be spared.
        img = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22180%22 height=%22160%22%3E%3Crect width=%22180%22 height=%22160%22 fill=%22%23ddd%22/%3E%3C/svg%3E'
        clean = f"""
<header style="height:52px;display:flex;align-items:center;padding:0 16px"><span>慢冲</span></header>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:12px">
  <div>A</div><div>B</div><div>C</div><div>D</div>
</div>
<div class="quick">
  <div style="height:220px"><img src="{img}" style="width:160px;height:160px;display:block"><div>商品一</div><div>¥120</div></div>
  <div style="height:220px"><img src="{img}" style="width:160px;height:160px;display:block"><div>商品二</div><div>¥160</div></div>
  <div style="height:220px"><img src="{img}" style="width:160px;height:160px;display:block"><div>商品三</div><div>¥190</div></div>
  <div style="height:220px"><img src="{img}" style="width:160px;height:160px;display:block"><div>商品四</div><div>¥220</div></div>
</div>
<nav class="bnav"><a href="#">冲煮</a><a href="#">豆仓</a><a href="#">日志</a></nav>"""
        self.assertEqual(self.lint_fixture(clean, style, size='390x844'), {})

    def test_lint_deco_icon_circles_flags_three_colored_shells_and_spares_plain_logos_and_fab(self):
        style = """
.shell{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:50%;margin-right:12px}
.gray{background:#f3f4f6}.fab{position:fixed;right:20px;bottom:20px;width:48px;height:48px;border-radius:50%;background:#2563eb;color:#fff;border:0}
"""
        svg = '<svg width="18" height="18"><rect width="18" height="18" fill="currentColor"/></svg>'
        hints = self.lint_fixture(f"""
<div class="shell" style="background:rgba(22,163,74,.16)">{svg}</div>
<div class="shell" style="background:rgba(37,99,235,.16)">{svg}</div>
<div class="shell" style="background:rgba(147,51,234,.16)">{svg}</div>""", style)
        self.assertEqual(set(hints), {'decoIconCircles'})
        img = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2236%22 height=%2236%22%3E%3Ccircle cx=%2218%22 cy=%2218%22 r=%2218%22 fill=%22%232563eb%22/%3E%3C/svg%3E'
        hints = self.lint_fixture(f"""
<header><a class="logo" href="#"><span class="shell" style="background:rgba(37,99,235,.16)">{svg}</span></a></header>
<div class="avatar"><img src="{img}" width="36" height="36"></div>
<div class="shell gray">{svg}</div><div class="shell gray">{svg}</div><div class="shell gray">{svg}</div>
<button class="fab" aria-label="Add">{svg}</button>""", style)
        self.assertEqual(hints, {})

    def test_lint_bilingual_leakage_flags_english_sentences_in_zh_pages_and_spares_brands_and_code(self):
        hints = self.lint_fixture("""
<h1>青野营地 · 山野避世居所</h1>
<p>Awakening senses in the wild.</p>
<p>这里远离城市喧嚣，在清晨雾气中聆听竹林风声与溪流回响，适合周末放松身心。</p>
<p>Camp is not an escape but a return to quiet nature.</p>""", lang='zh-CN')
        self.assertEqual(set(hints), {'bilingualLeakage'})
        self.assertEqual(hints['bilingualLeakage']['count'], 2)
        # Short brand names, code blocks, headings, nav, all-caps slogans, proper nouns, and English pages must be spared.
        hints = self.lint_fixture("""
<h1>STAY WILD AND FREE FOREVER</h1>
<p>使用 Visual Studio Code Remote SSH 与 GitHub Copilot 完成部署，执行 <code>npm run build and deploy now</code> 即可上线。</p>""", lang='zh-CN')
        self.assertEqual(hints, {})

    def test_lint_spares_legitimate_patterns_and_review_probes(self):
        # 1. feature-grid: 6-card h3(600)+p(400) feature grid
        self.assertEqual(self.lint_fixture("""
<section style="display:grid;grid-template-columns:repeat(3,1fr);gap:32px">
  <div><h3>快速部署</h3><p>一键发布到全球节点，无需配置。</p></div>
  <div><h3>安全合规</h3><p>默认加密存储，满足审计要求。</p></div>
  <div><h3>团队协作</h3><p>评论与审批流，内置权限控制。</p></div>
  <div><h3>数据洞察</h3><p>实时看板，按维度切片分析。</p></div>
  <div><h3>开放接口</h3><p>完整 REST 与 Webhook 能力。</p></div>
  <div><h3>全天支持</h3><p>工程师七乘二十四小时在线。</p></div>
</section>""", "h3{font-weight:600;font-size:18px;margin:0}"), {})

        # 2. bold-nums: 404 heading + single pricing number
        self.assertEqual(self.lint_fixture("""
<h1 style="font-size:160px;font-weight:800;margin:0">404</h1>
<p>页面走丢了</p>
<div style="font-size:40px;font-weight:700">$29/mo</div>"""), {})

        # 3. hairline: single-edge inset 1px divider
        self.assertEqual(self.lint_fixture("""
<ul style="list-style:none;padding:0;width:600px">
  <li class="r">第一行内容 说明文字</li><li class="r">第二行内容 说明文字</li>
  <li class="r">第三行内容 说明文字</li><li class="r">第四行内容 说明文字</li>
</ul>""", ".r{box-shadow:inset 0 -1px 0 rgba(0,0,0,.1);padding:14px 0;min-height:24px}"), {})

        # 4. range-thin: 24px touch-target range input with transparent bg and 4px track
        self.assertEqual(self.lint_fixture(
            '<input type="range" class="rg">',
            ".rg{-webkit-appearance:none;appearance:none;width:240px;height:24px;background:transparent}"
            ".rg::-webkit-slider-runnable-track{height:4px;background:#ccc;border-radius:2px}"
            ".rg::-webkit-slider-thumb{-webkit-appearance:none;width:16px;height:16px;margin-top:-6px;border-radius:50%;background:#111}"), {})

        # 5. blog-tags: brand-colored category labels (not status slop)
        self.assertEqual(self.lint_fixture("""
<ul style="list-style:none;padding:0">
  <li><span class="cat">设计</span><h3>如何做一张好海报</h3></li>
  <li><span class="cat">工程</span><h3>我们如何重写编译器</h3></li>
  <li><span class="cat">产品</span><h3>新版本发布说明</h3></li>
</ul>""", ".cat{color:#2563eb;font-size:13px}"), {})

        # 6. fin-arrows: financial terminal ▲/▼ gain/loss arrows
        self.assertEqual(self.lint_fixture("""
<table>
  <tr><td>AAPL</td><td class="up">▲ 2.4%</td></tr>
  <tr><td>MSFT</td><td class="up">▲ 1.1%</td></tr>
  <tr><td>NVDA</td><td class="up">▲ 3.0%</td></tr>
</table>""", ".up{color:#16a34a}"), {})

        # 7. mobile-ios: iOS Large Title header + 5-item fixed bottom tab bar
        self.assertEqual(self.lint_fixture("""
<header style="padding:8px 16px"><div style="height:44px;display:flex;align-items:center;justify-content:space-between"><a href="#">返回</a><a href="#">编辑</a></div><h1 style="font-size:34px;margin:0;line-height:44px">信息</h1></header>
<nav style="position:fixed;bottom:0;left:0;right:0;height:60px;display:flex;justify-content:space-around;background:#fff"><a href="#">首页</a><a href="#">发现</a><a href="#">发布</a><a href="#">消息</a><a href="#">我的</a></nav>""", size='390x844'), {})

        # 8. mobile-2x2: static 2x2 feature grid on mobile landing page
        self.assertEqual(self.lint_fixture("""
<section style="display:grid;grid-template-columns:1fr 1fr;gap:16px">
  <div><svg width="24" height="24"><rect width="24" height="24"/></svg><h4>极速</h4><p>毫秒级响应</p></div>
  <div><svg width="24" height="24"><rect width="24" height="24"/></svg><h4>稳定</h4><p>多活容灾</p></div>
  <div><svg width="24" height="24"><rect width="24" height="24"/></svg><h4>安全</h4><p>端到端加密</p></div>
  <div><svg width="24" height="24"><rect width="24" height="24"/></svg><h4>开放</h4><p>丰富的接口</p></div>
</section>""", "section>div{min-height:90px}", size='390x844'), {})

        # 9. steps: numbered step circles 1/2/3
        self.assertEqual(self.lint_fixture("""
<ol style="list-style:none;padding:0">
  <li><span class="n">1</span>注册账号</li>
  <li><span class="n">2</span>连接仓库</li>
  <li><span class="n">3</span>一键发布</li>
</ol>""", ".n{display:inline-flex;width:32px;height:32px;border-radius:50%;background:#2563eb;color:#fff;align-items:center;justify-content:center;margin-right:8px}"), {})

        # 10. zh-slogan: Chinese page with all-caps English h1 slogan and Title-Case tech product name
        self.assertEqual(self.lint_fixture("""
<h1>STAY WILD AND FREE FOREVER</h1>
<p>2026 秋冬系列，城市机能与户外美学的融合，限量发售，敬请期待。</p>
<p>本文介绍如何在 Visual Studio Code Remote SSH 中调试项目，以及常见问题的排查方法。</p>""", lang='zh-CN'), {})
        hints = self.lint_fixture("""
<h1>Kanso Press Espresso Machine</h1>
<p>Precision manual espresso crafted for quiet morning rituals at home.</p>""", lang='en')
        self.assertEqual(hints, {})

    def test_full_page_notice_for_inner_scrollers_and_fixed_shells(self):
        def run(markup, style, *args):
            self.page.write_text('<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><style>'
                                 + style + '</style>' + markup, encoding='utf-8')
            output = self.folder / 'full-note'
            result = self.shoot(output, '--size', '1000x700', '--force', *args)
            return result.stdout, json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        shell = 'html,body{height:100%;margin:0;overflow:hidden}.pane{height:100vh;overflow:auto}.tall{height:2400px}'
        stdout, entry = run('<div class="pane"><div class="tall">Inner scroller</div></div>', shell, '--full')
        self.assertIn('页面本身不滚动', stdout)
        self.assertIn('页面本身不滚动', entry['note'])
        stdout, entry = run('<div class="pane"><div class="tall">Inner scroller</div></div>', shell)
        self.assertNotIn('--full：', stdout)
        self.assertNotIn('note', entry)
        fixed = 'body{margin:0}aside{position:fixed;left:0;top:0;width:220px;height:100vh;background:#eee}main{margin-left:220px;height:2400px}'
        stdout, entry = run('<aside>Sidebar</aside><main>Long page</main>', fixed, '--full')
        self.assertIn('固定侧栏或外壳', stdout)
        stdout, entry = run('<header style="position:sticky;top:0;height:56px;background:#eee">Bar</header><main style="height:2400px">Long page</main>',
                            'body{margin:0}', '--full')
        self.assertNotIn('--full：', stdout)
        self.assertNotIn('note', entry)

    def test_horizontal_overflow_is_only_an_issue_with_three_visible_examples(self):
        markup = '''<div style="width:1500px;display:none">Hidden</div>
<div style="width:1500px;visibility:hidden">Invisible</div>
<div style="opacity:0"><div style="width:1500px">AB</div></div>'''
        markup += ''.join(f'<div id="wide-{i}" class="wide" style="width:{1100+i*10}px">Wide row</div>' for i in range(4))
        hints = self.lint_fixture(markup)
        self.assertEqual(hints, {})
        entry = json.loads((self.folder / 'lint-fixture/report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(len(entry['issues']), 1)
        issue = entry['issues'][0]
        self.assertRegex(issue, r'^横向溢出：页面宽 \d+px，视口 1000px')
        self.assertEqual(issue.count('超出 '), 3)
        for index in range(3):
            self.assertIn(f'div#wide-{index}.wide 超出 {124 + index * 10}px', issue)
        self.assertNotIn('#wide-3', issue)

    def test_overflow_spares_root_clipping_local_carousels_and_two_pixels(self):
        self.page.write_text('''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><style>
html,body{margin:0;font:16px/1.6 sans-serif;color:#111;background:white}
.carousel{width:300px;overflow-x:auto}.carousel.scroll{overflow-x:scroll}.track{width:1400px}
.bleed{width:1002px}
</style><div class="carousel"><div class="track">Local carousel</div></div>
<div class="carousel scroll"><div class="track">Local scroll</div></div><div class="bleed">Two pixel tolerance</div>
<script>const state=new URLSearchParams(location.search).get('state');
if(state && state!=='local') {
  const [tag,overflow]=state.split('-');document.querySelector(tag).style.overflowX=overflow;
  document.querySelector('.bleed').style.width='1400px';
}</script>''', encoding='utf-8')
        output = self.folder / 'safe-overflow'
        self.shoot(output, '--size', '1000x900', '--states', 'local,html-hidden,html-clip,body-hidden,body-clip')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(len(report), 5)
        for entry in report:
            self.assertEqual(entry['lint'], [], entry)
            self.assertEqual(entry['issues'], [], entry)

    def test_compare_against_reference(self):
        reference = self.folder / "reference"
        self.shoot(reference, "--states", "a", "--size", "800x600")
        same = self.folder / "same"
        self.shoot(same, "--states", "a", "--size", "800x600", "--compare", str(reference / "a.png"))
        entry = json.loads((same / "report.json").read_text(encoding="utf-8"))[0]
        self.assert_artifacts(same, ("a-compare.png",))
        self.assertLess(entry["compare"]["overall"], 1)
        other = self.folder / "other"
        result = self.shoot(other, "--states", "b", "--size", "800x600", "--compare", str(reference / "a.png"))
        entry = json.loads((other / "report.json").read_text(encoding="utf-8"))[0]
        self.assertGreater(entry["compare"]["overall"], 20)
        self.assertEqual(len(entry["compare"]["cells"]), 9)
        self.assertIn("差异明显的像素占", result.stdout)
        missing = subprocess.run([NODE, str(SCRIPT), str(self.page), "--compare", str(self.folder / "nope.png")],
                                 cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("找不到参考图", missing.stderr)

    def test_reports_blank_webgl_canvas(self):
        # 同一块画布已经拿了 2d 上下文，再要 webgl 必然失败，用它模拟“截图成功但画布是空的”
        self.page.write_text(self.page.read_text(encoding="utf-8").replace("</body>", '''
<canvas id="bad"></canvas><canvas id="good"></canvas>
<script>
const bad = document.querySelector('#bad'); bad.getContext('2d'); bad.getContext('webgl');
const good = document.querySelector('#good'); good.getContext('webgl2') || good.getContext('webgl');
</script></body>'''), encoding="utf-8")
        output = self.folder / "webgl"
        self.shoot(output)
        issues = "\n".join(json.loads((output / "report.json").read_text(encoding="utf-8"))[0]["issues"])
        self.assertIn("WebGL：1 个画布没能创建绘图上下文", issues)

    def run_failure(self, output, *args):
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), "--out", str(output), *args],
                                cwd=ROOT, env=self.env, capture_output=True, text=True, timeout=110, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        return result

    def test_fill_replaces_and_fires_events_while_type_inserts_at_cursor(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,">
<input id="insert" value="seed"><input id="replace" value="old value">
<textarea aria-label="Message box">old text</textarea><input id="empty" value="old value">
<div id="rich" contenteditable="true">old content</div><button id="verify">Verify</button>
<script>
const insert=document.querySelector('#insert'); insert.onfocus=()=>insert.setSelectionRange(2,2);
const changes={};
for(const el of document.querySelectorAll('#replace,textarea,#empty,#rich')) {
  changes[el.id||'textarea']=[];
  for(const event of ['input','change'])el.addEventListener(event,e=>{
    if(!e.bubbles)console.error('fill-event-not-bubbling');
    changes[el.id||'textarea'].push([event,el.isContentEditable?el.textContent:el.value]);
  });
}
document.querySelector('#verify').onclick=()=>{
  if(insert.value!=='seXed')console.error('type-did-not-insert-at-cursor');
  for(const [key,value] of Object.entries({replace:'new value',textarea:'new text',empty:'',rich:'new content'})) {
    const el=key==='textarea'?document.querySelector('textarea'):document.getElementById(key);
    if((el.isContentEditable?el.textContent:el.value)!==value ||
       JSON.stringify(changes[key])!==JSON.stringify([['input',value],['change',value]]))console.error('fill-failed-'+key);
  }
};</script>''', encoding='utf-8')
        output = self.folder / 'fill'
        self.shoot(output, '--size', 'desktop', '--steps', 'type #insert X; fill #replace "new value"; '
                   'fill [aria-label="Message box"] "new text"; fill #empty ""; '
                   'fill #rich "new content"; click #verify')
        self.assertEqual(json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues'], [])

    def test_fill_rejects_non_editable_elements_with_context(self):
        result = self.run_failure(self.folder / 'fill-invalid', '--steps', 'fill #go hello')
        self.assertIn('第 1 步「fill #go hello」', result.stderr)
        self.assertIn('fill 需要输入框、文本域或可编辑元素', result.stderr)
        self.assertIn('例如 fill #message "hello world"', result.stderr)

    def test_click_doubleclick_and_hover_warn_about_blocker_and_still_execute(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
#target,.veil{position:absolute;left:20px;top:20px;width:120px;height:60px}.veil{z-index:2}
#verify{position:absolute;left:200px;top:20px}</style>
<button id="target">Target</button><div class="veil">Overlay</div><button id="verify">Verify</button>
<script>
let clicks=0,doubles=0,hovers=0,hits=0;
document.querySelector('.veil').onclick=()=>clicks++;
document.querySelector('.veil').ondblclick=()=>doubles++;
document.querySelector('.veil').onmouseenter=()=>hovers++;
document.querySelector('#target').onclick=()=>hits++;
document.querySelector('#verify').onclick=()=>{
if(clicks!==3 || doubles!==1 || hovers!==1 || hits!==0)console.error('blocked-actions-not-executed');
};</script>''', encoding='utf-8')
        output = self.folder / 'blocked'
        result = self.shoot(output, '--steps', 'hover #target; click #target; dblclick #target; click #verify')
        issues = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues']
        self.assertEqual(len(issues), 3, issues)
        for i, action in enumerate(['hover', 'click', 'dblclick'], 1):
            message = f'第 {i} 步「{action} #target」：中心点被 div.veil 挡住'
            self.assertIn(message, issues[i - 1])
            self.assertIn(message, result.stdout)
            self.assertIn('动作仍照常执行', issues[i - 1])
        self.assertIn('发现 3 个问题', result.stdout)

    def test_descendant_at_center_is_not_a_blocker_and_mark_does_not_warn(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
#target{width:120px;height:60px}#target span{display:block;width:100%;height:100%}</style>
<button id="target"><span>Target</span></button><button id="disabled" disabled>Disabled</button>
<script>let count=0;document.querySelector('#target').onclick=()=>count++;
document.querySelector('#target').ondblclick=()=>{if(count!==3)console.error('descendant-click-failed')};</script>''', encoding='utf-8')
        output = self.folder / 'descendant'
        result = self.shoot(output, '--steps', 'hover #target; click #target; dblclick #target', '--mark', '#disabled')
        self.assertEqual(json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues'], [])
        self.assertNotIn('提示：第', result.stdout)

    def test_disabled_reasons_are_warnings_and_do_not_stop_actions(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>button{width:100px;height:50px}</style>
<button id="disabled" disabled>Disabled</button><button id="aria" aria-disabled="true">Aria</button>
<button id="pointer" style="pointer-events:none">Pointer</button>
<fieldset disabled><button id="inherited">Inherited</button></fieldset><button id="verify">Verify</button>
<script>let count=0;document.querySelector('#aria').onclick=()=>count++;
document.querySelector('#verify').onclick=()=>{if(count!==1)console.error('aria-action-stopped')};</script>''', encoding='utf-8')
        output = self.folder / 'disabled'
        result = self.shoot(output, '--size', 'desktop', '--steps', 'hover #disabled; click #aria; '
                            'dblclick #pointer; click #inherited; click #verify')
        issues = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues']
        for step, reason in [('hover #disabled', 'disabled'), ('click #aria', 'aria-disabled="true"'),
                             ('dblclick #pointer', 'pointer-events: none'), ('click #inherited', 'disabled')]:
            self.assertTrue(any(f'「{step}」：目标处于禁用状态（{reason}）' in issue for issue in issues), issues)
            self.assertIn(reason, result.stdout)
        self.assertFalse(any('控制台错误' in issue for issue in issues), issues)
        self.assertIn(f'发现 {len(issues)} 个问题', result.stdout)

    def test_action_warnings_are_in_recording_and_motion_reports(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
#target,#overlay{position:absolute;top:20px;left:20px;width:100px;height:50px}#overlay{z-index:2}</style>
<button id="target" aria-disabled="true">Target</button><div id="overlay">Overlay</div>''', encoding='utf-8')
        output = self.folder / 'warning-record'
        result = self.shoot(output, '--motion', '--record', '--steps', 'click #target', '--hold', '0')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(len(report), 2)
        self.assertIn('motion', report[0])
        for entry in report:
            self.assertTrue(any('中心点被 div#overlay 挡住' in issue for issue in entry['issues']), entry)
            self.assertTrue(any('aria-disabled="true"' in issue for issue in entry['issues']), entry)
        self.assertIn('中心点被 div#overlay 挡住', result.stdout)
        self.assertIn(f"发现 {sum(len(r['issues']) for r in report)} 个问题", result.stdout)
        # A later failure must not erase warnings already raised by the recording.
        failed = self.folder / 'warning-before-failure'
        result = self.run_failure(failed, '--record', '--steps', 'click #target; click .missing', '--hold', '0')
        entry = json.loads((failed / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertTrue(entry['failed'])
        self.assertTrue(any('中心点被 div#overlay 挡住' in issue for issue in entry['issues']), entry)
        self.assertTrue(any('aria-disabled="true"' in issue for issue in entry['issues']), entry)
        self.assertTrue(any('找不到元素 .missing' in issue for issue in entry['issues']), entry)
        self.assertIn(f"发现 {len(entry['issues'])} 个问题", result.stdout)
        self.assertEqual(list(failed.glob('frames*')), [])

    def test_missing_elements_explain_iframe_and_open_shadow_root_scope(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,">
<iframe srcdoc="<button id='framed'>Framed</button>"></iframe><iframe srcdoc="<p>Another frame</p>"></iframe>
<div id="host"></div><div id="closed"></div><script>
const root=document.querySelector('#host').attachShadow({mode:'open'});
root.innerHTML='<button id="shadowed">Shadowed</button><div id="nested"></div>';
root.querySelector('#nested').attachShadow({mode:'open'}).innerHTML='<button>Nested</button>';
document.querySelector('#closed').attachShadow({mode:'closed'}).innerHTML='<button>Closed</button>';
</script>''', encoding='utf-8')
        for args in [('--steps', 'click #framed'), ('--steps', 'click text=Shadowed'),
                     ('--steps', 'fill #shadowed hello'), ('--mark', '#shadowed')]:
            with self.subTest(args=args):
                result = self.run_failure(self.folder / 'scope', *args)
                self.assertIn('找不到元素', result.stderr)
                self.assertIn('选择器只在主文档里找，页面里有 2 个 iframe、2 个开放的 shadow root', result.stderr)
        self.page.write_text('<!doctype html><link rel="icon" href="data:,"><body></body>', encoding='utf-8')
        result = self.run_failure(self.folder / 'no-roots', '--steps', 'click .missing')
        self.assertNotIn('选择器只在主文档里找', result.stderr)

    def test_missing_element_scope_counts_iframes_and_shadow_roots_independently(self):
        for markup, expected in [
            ('<iframe srcdoc="<p>Frame</p>"></iframe>', '1 个 iframe、0 个开放的 shadow root'),
            ('''<div id="host"></div><script>document.querySelector('#host').attachShadow({mode:'open'}).innerHTML='<p>Shadow</p>';</script>''',
             '0 个 iframe、1 个开放的 shadow root'),
        ]:
            with self.subTest(expected=expected):
                self.page.write_text('<!doctype html><link rel="icon" href="data:,">' + markup, encoding='utf-8')
                result = self.run_failure(self.folder / 'root-counts', '--steps', 'click .missing')
                self.assertIn(expected, result.stderr)

    def test_actions_text_selectors_and_marks(self):
        self.page.write_text('''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><style>
body{margin:0;padding:20px}button{padding:12px}.hidden{display:none}</style>
<div class="nav"><button aria-label="Send money">More</button><button id="double">Undo</button></div>
<input aria-label="Message box"><select id="choice"><option value="a">First</option><option value="b">Second item</option></select>
<div id="status"></div><button class="hidden">More</button><div data-label="a;b">Semicolon</div>
<script>
let count=0; document.querySelector('[aria-label]').onclick=()=>count++;
document.querySelector('#double').ondblclick=()=>count+=10;
document.querySelector('#double').onmouseenter=()=>document.body.dataset.hover='yes';
for(const event of ['input','change']) document.querySelector('#choice').addEventListener(event,()=>document.body.dataset[event]='yes');
setTimeout(()=>{const b=document.createElement('button');b.textContent='Ready';document.body.append(b)},700);
setInterval(()=>document.querySelector('#status').textContent=JSON.stringify({count,text:document.querySelector('input').value,choice:document.querySelector('select').value,hover:document.body.dataset.hover,input:document.body.dataset.input,change:document.body.dataset.change}),30);
</script>''', encoding="utf-8")
        output = self.folder / "actions"
        result = self.shoot(output, "--steps", 'click text=More; click [aria-label="Send money"]; '
                            'click "[aria-label=\\"Send money\\"]"; hover button:has-text("Undo"); '
                            'doubleclick button:has-text(\'Undo\'); fill [aria-label="Message box"] "hello world"; '
                            'press ControlOrMeta+A; type "body input" "replacement"; select #choice b; '
                            'select #choice "Second item"; waitfor text=Ready; sleep 0.1s; '
                            'click [data-label="a;b"]; click :has-text("Semicolon")',
                            "--mark", '1=text=More; 2=button:has-text("Undo")')
        self.assert_artifacts(output, ("page.png", "page-marked.png"))
        # The report includes console output only on errors, so assert browser state through a guard.
        self.page.write_text(self.page.read_text(encoding='utf-8').replace('setInterval(()=>document', '''setTimeout(()=>{
if(count!==13 || document.querySelector('input').value!=='replacement' || document.querySelector('select').value!=='b' || document.body.dataset.hover!=='yes' || document.body.dataset.input!=='yes' || document.body.dataset.change!=='yes') console.error('action-guard-failed');
},2600);setInterval(()=>document'''), encoding='utf-8')
        self.shoot(self.folder / "guard", "--steps", 'click text=More; click [aria-label="Send money"]; '
                   'click "[aria-label=\\"Send money\\"]"; hover button:has-text("Undo"); '
                   'dblclick button:has-text("Undo"); type [aria-label="Message box"] "hello world"; '
                   'key ControlOrMeta+A; type "body input" replacement; select #choice "Second item"; wait 2000')
        report = json.loads((self.folder / "guard/report.json").read_text(encoding='utf-8'))
        self.assertEqual(report[0]["issues"], [], result.stdout)

    def test_selector_errors_include_context_and_hints(self):
        for raw, expected in [
            ('wait 0; click [id="missing"]', ('第 2 步', 'click [id="missing"]', 'id="go"')),
            ('click text=切', ('',)),  # containment fallback succeeds, tested separately
            ('click text=切换不存在', ('可见文字', '切换')),
            ('click body .missing', ('"body" 匹配 1 个元素',)),
            ('click button:unknown', ('不是合法的 CSS', 'text="Send money"', 'button:has-text("Undo")')),
            ('waitfor .missing', ('第 1 步', 'waitfor .missing', '找不到元素')),
        ]:
            if expected == ('',):
                # POSIX hands argv over as bytes in the locale's encoding and node reads them as UTF-8, so under a
                # non-UTF-8 locale this selector is garbled before the tool sees it. Windows passes Unicode.
                if sys.platform == 'win32' or sys.getfilesystemencoding().lower().replace('-', '') == 'utf8':
                    self.shoot(self.folder / "contained", "--steps", raw)
                continue
            with self.subTest(raw=raw):
                result = self.run_failure(self.folder / "missing", "--steps", raw)
                for text in expected:
                    self.assertIn(text, result.stderr)
        self.run_failure(self.folder / "mark-invalid", "--mark", "button:unknown")

    def test_playwright_selectors_find_the_intended_elements(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>button{margin:8px}</style>
<button onclick="hits.push('contains')">Save draft</button>
<button onclick="hits.push('exact')">Save</button>
<button onclick="hits.push('wrong')">Save more</button>
<button data-select="0842" onclick="hits.push('numeric')">Numeric</button>
<div><button class="item" onclick="hits.push('wrong')">First</button></div>
<p>Different sibling</p><button class="item" onclick="hits.push('nth')">Second</button>
<button onclick="hits.push('bare')">Unique nested <span>Target</span></button>
<button onclick="hits.push('chain')">4 replies</button>
<button data-label='literal :has-text("x") &gt;&gt; nth=1' onclick="hits.push('literal')">Literal</button>
<button id="verify" onclick="if(hits.join(',')!=='contains,exact,numeric,nth,bare,chain,literal')console.error(hits)">Verify</button>
<script>const hits=[];</script>''', encoding='utf-8')
        output = self.folder / 'playwright'
        self.shoot(output, '--size', 'desktop', '--steps',
                   '''click button:has-text("Save draft"); click button:text-is('Save');
click [data-select=0842]; click ".item >> nth=1"; click :has-text("Target");
click button:has-text(4):has-text(replies); click [data-label='literal :has-text("x") >> nth=1']; click #verify''',
                   '--mark', '1=button:text-is("Save"); 2=[data-select=0842]; 3=.item >> nth=1')
        self.assertEqual(json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues'], [])
        self.assert_artifacts(output, ('page.png', 'page-marked.png'))
        # Corpus calls also omit text quotes and escape nested quotes around the whole selector.
        self.shoot(self.folder / 'unquoted-text', '--steps', 'hover "button:text-is(Save)"; hover "button:has-text(\\"Save draft\\")"')

    def test_playwright_exact_text_and_nth_do_not_fall_back(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,">
<button>Save more</button><button class="item" hidden>Hidden</button><button class="item">Visible</button>''', encoding='utf-8')
        result = self.run_failure(self.folder / 'exact-missing', '--steps', 'wait 0; click button:text-is("Save")')
        self.assertIn('第 2 步', result.stderr)
        self.assertIn('找不到元素', result.stderr)
        result = self.run_failure(self.folder / 'hidden-nth', '--steps', 'click .item >> nth=0')
        self.assertIn('都不可见', result.stderr)
        result = self.run_failure(self.folder / 'missing-nth', '--steps', 'click .item >> nth=2')
        self.assertIn('找不到元素', result.stderr)
        self.shoot(self.folder / 'last-nth', '--steps', 'hover .item >> nth=-1')

    def test_unsupported_playwright_combinations_give_context_and_copyable_examples(self):
        for selector, rewrite in [('button:has-text("Save") > span', 'text="Save"'),
                                 ('.item >> nth=one', '.item >> nth=1'),
                                 (':is(button:has-text("Save"))', 'text="Save"'),
                                 ('button:has-text("Save") >> text=Draft', 'text="Save"')]:
            with self.subTest(selector=selector):
                result = self.run_failure(self.folder / 'unsupported', '--steps', 'wait 0; hover ' + selector)
                self.assertIn('第 2 步', result.stderr)
                self.assertIn('收到 ' + selector, result.stderr)
                self.assertIn('例如 hover ' + rewrite, result.stderr)
        result = self.run_failure(self.folder / 'unsupported-mark', '--mark', '.item >> nth=one')
        self.assertIn('--mark', result.stderr)
        self.assertIn('收到 .item >> nth=one', result.stderr)
        result = self.run_failure(self.folder / 'unsupported-fill', '--steps', 'fill ".item >> nth=one" hello')
        self.assertIn('例如 fill ".item >> nth=1" "hello"', result.stderr)

    def test_visible_element_does_not_scroll_and_offscreen_does(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
body{margin:0;height:2400px}#top{position:absolute;top:40px}#bottom{position:absolute;top:1800px}</style>
<button id="top">Top</button><button id="bottom">Bottom</button><script>
let last=0;topButton=document.querySelector('#top');topButton.onmouseenter=()=>{if(scrollY!==0)console.error('visible-scrolled')};
topButton.onclick=()=>{if(scrollY!==0)console.error('visible-scrolled')};
document.querySelector('#bottom').onclick=()=>{if(scrollY===0)console.error('offscreen-not-scrolled')};
</script>''', encoding='utf-8')
        self.shoot(self.folder / "scroll", "--size", "desktop", "--steps", "hover #top; click #top; click #bottom")
        self.assertEqual(json.loads((self.folder / "scroll/report.json").read_text(encoding='utf-8'))[0]["issues"], [])

    def test_query_multiple_zooms_and_groups_reset(self):
        self.page.write_text(self.page.read_text(encoding='utf-8').replace('</body>', '''<script>
if(new URLSearchParams(location.search).get('a')!=='1' || new URLSearchParams(location.search).get('b')!=='two words')console.error('query-missing');
document.querySelector('#go').addEventListener('click',()=>{if(document.body.dataset.state!=='b')console.error('group-not-reset')});
</script></body>'''), encoding='utf-8')
        output = self.folder / "multiple"
        self.shoot(output, "--size=desktop", "--zoom=1,2", "--query", "a=1&b=two+words", "--states", "a",
                   "--steps", "open: click body #go", "--steps", "send: click #go")
        self.assert_artifacts(output, ("a-open.png", "a-send.png", "a-open-@2x.png", "a-send-@2x.png"))
        report = json.loads((output / "report.json").read_text(encoding='utf-8'))
        self.assertTrue(all(r["issues"] == [] for r in report))
        self.assertEqual([r["zoom"] for r in report], [1, 1, 2, 2])
        aliases = self.folder / "aliases"
        self.shoot(aliases, "--size", "phone,800x600", "--query", "a=1&b=two+words")
        self.assert_artifacts(aliases, ("page-390x844.png", "page-800x600.png"))

    def test_named_and_unnamed_record_groups(self):
        output = self.folder / "record-groups"
        self.shoot(output, "--record", "--hold=100", "--wait=0", "--steps", "open: click #go", "--steps", "click #go")
        self.assert_artifacts(output, ("motion-open-start.jpg", "motion-open-mid.jpg", "motion-open-end.jpg", "motion-2-end.jpg"))
        if shutil.which('ffmpeg'):
            self.assert_artifacts(output, ("record-open.mp4", "record-2.mp4"))
        self.assertEqual(len(json.loads((output / "report.json").read_text(encoding='utf-8'))), 2)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed for complete evidence')
    def test_evidence_all_artifacts_and_partial_failure(self):
        output = self.folder / "evidence"
        ev_result = self.shoot(output, "--evidence", "--states=a,b", "--hold=100", "--steps", "toggle: click #go")
        self.assertIn("评审交接：", ev_result.stdout)
        self.assertIn("reviewer-manual.md", ev_result.stdout)
        self.assert_artifacts(output, ("a.png", "b.png", "a-masked.png", "b-masked.png", "sheet.png", "sheet-masked.png",
                                      "a-@2x.png", "record-entry.mp4", "motion-entry-start.jpg", "motion-entry-mid.jpg", "motion-entry-end.jpg",
                                      "record-toggle.mp4", "motion-toggle-start.jpg", "motion-toggle-mid.jpg", "motion-toggle-end.jpg"))
        report = json.loads((output / "report.json").read_text(encoding='utf-8'))
        self.assertTrue(any(r["file"] == "motion-probe-toggle" for r in report))
        self.assertFalse((output / 'b-@2x.png').exists(), 'Default evidence still gives only the first state a 2x shot')
        failed = self.folder / "partial"
        result = self.run_failure(failed, "--evidence", "--hold=100", "--steps", "broken: click .missing", "--steps", "good: click #go")
        self.assert_artifacts(failed, ("page.png", "page-@2x.png", "record-entry.mp4", "record-good.mp4", "report.json"))
        report = json.loads((failed / "report.json").read_text(encoding='utf-8'))
        self.assertEqual(sum(r.get("failed", False) for r in report), 2)
        self.assertIn("失败", result.stdout)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed for complete evidence')
    def test_evidence_explicit_zooms_cover_each_state_and_entry_starts_blank(self):
        import struct
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
body{margin:0;background:#223344}#box{width:120px;height:120px;background:blue;animation:appear .36s linear both}
@keyframes appear{from{opacity:0}to{opacity:1}}#go{position:absolute;top:200px}
</style><div id="box"></div><button id="go">Change</button><script>
if(innerWidth!==800 || innerHeight!==600)console.error('zoom-changed-layout');
if(new URLSearchParams(location.search).get('state')==='b')document.body.style.background='#441122';
document.querySelector('#go').onclick=()=>document.body.style.background='#151515';
</script>''', encoding='utf-8')
        for option, zooms in [('--zoom=1', [1]), ('--zoom=1,2', [1, 2]), ('--zoom=2,3', [2, 3])]:
            with self.subTest(option=option):
                output = self.folder / ('evidence-' + '-'.join(map(str, zooms)))
                self.shoot(output, '--evidence', '--states', 'a,b', '--size', '800x600', option,
                           '--hold', '50', '--steps', 'change: click #go')
                report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
                shots = [entry for entry in report if entry['file'].endswith('.png')]
                self.assertEqual([(entry['zoom'], entry['state']) for entry in shots],
                                 [(zoom, state) for zoom in zooms for state in ['a', 'b']])
                self.assertTrue(all(entry['issues'] == [] for entry in shots), shots)
                for zoom in zooms:
                    suffix = '' if zoom == 1 else f'-@{zoom}x'
                    for state in ['a', 'b']:
                        name = f'{state}{suffix}.png'
                        dimensions = struct.unpack('>II', (output / name).read_bytes()[16:24])
                        self.assertEqual(dimensions, (800 * zoom, 600 * zoom))
                        self.assert_artifacts(output, (name, f'{state}{suffix}-masked.png'))
                    # Single-zoom sheets keep their existing names.
                    sheet_suffix = suffix if len(zooms) > 1 else ''
                    self.assert_artifacts(output, (f'sheet{sheet_suffix}.png', f'sheet{sheet_suffix}-masked.png'))
                if 1 not in zooms:
                    self.assertFalse((output / 'a.png').exists())
                if 2 not in zooms:
                    self.assertFalse((output / 'a-@2x.png').exists())
                entry = next(item for item in report if item.get('group') == 'entry')
                self.assertEqual(entry['sampling']['mode'], 'entry')
                first = self.frame_pixel(output / 'record-entry.mp4')
                self.assertTrue(all(channel > 245 for channel in first), first)
                # Content frames must belong to the new page, not the previous dark completed page.
                self.assertNotEqual(self.frame_pixel(output / entry['frames']['start']['file']), (21, 21, 21))
                self.assertEqual(list(output.glob('frames*')), [])

    def test_browser_timeout_retries_once(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX launch wrapper')
        wrapper = self.folder / 'chrome-wrapper'
        marker = self.folder / 'launch-count'
        # Accelerate the startup watchdog, but launch a real browser on the second run.
        import shlex
        wrapper.write_text('#!/bin/sh\nif [ ! -f ' + shlex.quote(str(marker)) + ' ]; then\n'
                           'touch ' + shlex.quote(str(marker)) + '\nexec sleep 60\nfi\nexec '
                           + shlex.quote(self.browser) + ' "$@"\n', encoding='utf-8')
        wrapper.chmod(0o755)
        env, journal = self.transport_fault_env('launch')
        env['CHROME_PATH'] = str(wrapper)
        output = self.folder / 'retried'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output)],
                                cwd=ROOT, env=env, capture_output=True, text=True, timeout=110, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('45 秒内没有启动', result.stderr)
        self.assertIn('正在重试一次', result.stderr)
        self.assertIn('--timeout-scale 2', result.stderr)
        self.assertIn('同时开了很多个任务时会变慢', result.stderr)
        self.assert_artifacts(output, ('page.png', 'report.json'))
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])
        events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
        self.assertEqual([row['timeout'] for row in events if row.get('stage') == 'launch'], [45000, 90000])

    def test_navigation_aborted_once_is_retried(self):
        import http.server
        import threading
        requests = []

        class AbortFirst(http.server.BaseHTTPRequestHandler):
            def do_GET(handler):
                if handler.path != '/page':
                    handler.send_response(404)
                    handler.end_headers()
                    return
                requests.append(handler.path)
                if len(requests) == 1:
                    # A response without content cancels the navigation: the browser reports net::ERR_ABORTED.
                    handler.send_response(204)
                    handler.end_headers()
                    return
                body = b'<!doctype html><link rel="icon" href="data:,"><h1>loaded</h1>'
                handler.send_response(200)
                handler.send_header('Content-Type', 'text/html; charset=utf-8')
                handler.send_header('Content-Length', str(len(body)))
                handler.end_headers()
                handler.wfile.write(body)

            def log_message(*args):
                pass

        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), AbortFirst)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        output = self.folder / 'aborted-once'
        result = subprocess.run([NODE, str(SCRIPT), f'http://127.0.0.1:{server.server_port}/page', '--out', str(output)],
                                cwd=ROOT, env=self.env, capture_output=True, text=True, encoding='utf-8', timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(requests), 2, requests)
        self.assert_artifacts(output, ('page.png', 'report.json'))

    def test_navigation_timeout_retries_only_once(self):
        for always, expected in [(False, 0), (True, 1)]:
            with self.subTest(always=always):
                env, journal = self.transport_fault_env('navigate', always=always)
                journal.unlink(missing_ok=True)
                output = self.folder / f'navigation-timeout-{always}'
                result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output)],
                                        cwd=ROOT, env=env, capture_output=True, text=True, timeout=90, encoding='utf-8')
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
                events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
                self.assertEqual([row['fault'] for row in events if row.get('fault') == 'navigate'], ['navigate'] if not always else ['navigate', 'navigate'])
                if not always: self.assert_artifacts(output, ('page.png', 'report.json'))

    def test_run_leaves_no_browser_process_or_profile(self):
        output = self.folder / 'clean'
        self.shoot(output)
        self.assert_artifacts(output, ('page.png', 'report.json'))
        self.assert_no_browser_leftovers()

    def test_launcher_that_hands_off_and_exits_is_ready_and_cleaned(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX launch wrapper')
        import shlex
        # The spawned process starts the real browser in the background and exits at once. Its stderr never
        # reaches the tool, so readiness has to come from the DevToolsActivePort file in the profile.
        wrapper = self.folder / 'hand-off'
        wrapper.write_text('#!/bin/sh\nnohup ' + shlex.quote(self.browser) + ' "$@" >/dev/null 2>&1 &\nexit 0\n', encoding='utf-8')
        wrapper.chmod(0o755)
        output = self.folder / 'handed-off'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output)], cwd=ROOT,
                                env=dict(self.env, CHROME_PATH=str(wrapper)), capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_artifacts(output, ('page.png', 'report.json'))
        self.assert_no_browser_leftovers()

    def test_browser_that_never_becomes_ready_is_killed_by_profile(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX launch wrapper')
        # The launcher exits while a real browser keeps running on a profile inside the tool's temporary folder,
        # so no readiness signal ever appears. Killing the spawned process would not reach that browser.
        wrapper = self.folder / 'never-ready'
        wrapper.write_text('#!' + sys.executable + '\nimport subprocess, sys\n'
                           'args = [a + "/elsewhere" if a.startswith("--user-data-dir=") else a for a in sys.argv[1:]]\n'
                           'subprocess.Popen([' + repr(self.browser) + ', *args], stdout=subprocess.DEVNULL, '
                           'stderr=subprocess.DEVNULL, start_new_session=True)\n', encoding='utf-8')
        wrapper.chmod(0o755)
        watchlog = self.folder / 'watch-never.jsonl'; watchlog.write_text('', encoding='utf-8')
        preload = self.folder / 'handoff-watchdog.mjs'; preload.write_text(HANDOFF_WATCHDOG, encoding='utf-8')
        env = dict(self.env, CHROME_PATH=str(wrapper), NODE_OPTIONS='--import=' + preload.as_uri(), SHOOT_TEST_WATCHLOG=str(watchlog))
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(self.folder / 'never')], cwd=ROOT,
                                env=env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('浏览器启动失败', result.stderr)
        self.assert_no_browser_leftovers()
        watch_rows = [json.loads(line) for line in watchlog.read_text(encoding='utf-8').splitlines() if line.strip()]
        self.assertEqual([r[1] for r in watch_rows], [10000])


    def test_text_matching_priority_and_combo_modifiers(self):
        self.page.write_text('''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><style>button{padding:12px}</style>
<section><span>More</span><button id="clickable">More</button></section>
<div><button id="deep"><span>Deep</span></button></div><button id="partial">Send money now</button>
<div hidden><div><button>More</button></div></div><input id="edit"><button id="verify">Verify</button>
<script>
const hits=[];for(const id of ['clickable','deep','partial'])document.getElementById(id).onclick=()=>hits.push(id);
const keys=[];addEventListener('keydown',e=>keys.push([e.key,e.metaKey,e.ctrlKey,e.shiftKey]));
document.getElementById('verify').onclick=()=>{
if(hits.join(',')!=='clickable,deep,partial')console.error('text-priority-failed');
if(!keys.some(k=>k[0]==='A'&&k[1]) || !keys.some(k=>k[0]==='A'&&k[2]) || !keys.some(k=>k[0]==='Tab'&&k[3]))console.error('combo-modifiers-failed');
};</script>''', encoding='utf-8')
        output = self.folder / 'priorities'
        self.shoot(output, '--steps', 'click text=More; click text=Deep; click text="Send money"; '
                   'click #edit; key Meta+A; key Control+A; key Shift+Tab; click #verify')
        self.assertEqual(json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues'], [])

    def test_mark_and_waitfor_accept_later_visible_css_match(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><button class="target" hidden>Hidden</button>
<button class="target">Shown</button><div class="delayed" style="opacity:0">Ready</div>
<script>setTimeout(()=>document.querySelector('.delayed').style.opacity=1,800)</script>''', encoding='utf-8')
        output = self.folder / 'visible-match'
        self.shoot(output, '--steps', 'waitfor .target; waitfor .delayed', '--mark', '.target')
        self.assert_artifacts(output, ('page.png', 'page-marked.png'))

    def test_single_zoom_preserves_sheet_and_record_names(self):
        output = self.folder / 'zoom-sheet'
        self.shoot(output, '--zoom', '2', '--states', 'a,b', '--sheet', '--mask')
        self.assert_artifacts(output, ('a-@2x.png', 'sheet.png', 'sheet-masked.png'))
        output = self.folder / 'zoom-record'
        self.shoot(output, '--zoom', '2', '--record', '--steps', 'click #go', '--hold', '100')
        self.assert_artifacts(output, ('motion-start.jpg', 'motion-mid.jpg', 'motion-end.jpg'))
        if shutil.which('ffmpeg'):
            self.assert_artifacts(output, ('record.mp4',))


    def test_hidden_matches_report_count_reason_and_visible_example(self):
        cases = [
            ('style="display:none"', '', 'display:none'),
            ('style="visibility:hidden"', '', 'visibility:hidden'),
            ('style="width:0;height:0;padding:0;border:0"', '', '尺寸为 0'),
            ('', 'display:none', '被祖先 div#container 隐藏：display:none'),
            ('', 'visibility:hidden', '被祖先 div#container 隐藏：visibility:hidden'),
            ('', 'opacity:0', '被祖先 div#container 隐藏：opacity:0'),
        ]
        for attrs, parent_style, reason in cases:
            with self.subTest(reason=reason):
                self.page.write_text(f'''<!doctype html><link rel="icon" href="data:,">
<button data-view="activity">Activity</button><div id="container" style="{parent_style}">
<button data-view="accounts" {attrs}>Accounts</button><button data-view="accounts" {attrs}>Accounts 2</button></div>''', encoding='utf-8')
                result = self.run_failure(self.folder / 'hidden', '--size', 'desktop', '--steps', 'click [data-view="accounts"]')
                self.assertIn('匹配到 2 个元素', result.stderr)
                self.assertIn(reason, result.stderr)
                self.assertNotIn('找不到元素', result.stderr)
                self.assertIn('先执行让它出现的那一步', result.stderr)
                self.assertIn('例如 click [data-view="activity"]', result.stderr)
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><details id="tools">
<summary>Tools</summary><button data-view="accounts">Accounts</button></details>''', encoding='utf-8')
        result = self.run_failure(self.folder / 'closed', '--steps', 'click [data-view="accounts"]')
        self.assertIn('details 未展开', result.stderr)
        self.assertIn('例如 click #tools > summary', result.stderr)
        self.shoot(self.folder / 'opened', '--steps', 'click #tools > summary; click [data-view="accounts"]')

    def test_all_actions_choose_first_visible_match(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>button{padding:12px}</style>
<button class="target" hidden>Hidden</button><button class="target">Visible</button>
<input class="edit" hidden><input class="edit">
<select class="choice" hidden><option value="a">A</option><option value="b">B</option></select>
<select class="choice"><option value="a">A</option><option value="b">B</option></select>
<button class="double" hidden>Hidden</button><button class="double">Double</button>
<div class="drag" hidden>Hidden</div><div class="drag" style="width:100px;height:50px">Drag</div>
<button id="verify">Verify</button><script>
let clicked=0, hovered=false, doubled=false, dragged=false;
const target=document.querySelectorAll('.target')[1]; target.onclick=()=>clicked++; target.onmouseenter=()=>hovered=true;
document.querySelectorAll('.double')[1].ondblclick=()=>doubled=true;
document.querySelectorAll('.drag')[1].onmousedown=()=>dragged=true;
document.querySelector('#verify').onclick=()=>{
if(clicked!==1 || !hovered || !doubled || !dragged || document.querySelectorAll('.edit')[1].value!=='hello' || document.querySelectorAll('.choice')[1].value!=='b')console.error('visible-match-failed');
};</script>''', encoding='utf-8')
        output = self.folder / 'visible-actions'
        self.shoot(output, '--size', 'desktop', '--steps', 'hover .target; click .target; dblclick .double; '
                   'drag .drag 20 0; type .edit hello; select .choice b; waitfor .target; click #verify')
        self.assertEqual(json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['issues'], [])
        # waitfor must continue polling matches that exist but are still hidden.
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><button id="later" hidden>Ready</button>
<script>setTimeout(()=>document.querySelector('#later').hidden=false,700)</script>''', encoding='utf-8')
        self.shoot(self.folder / 'later', '--wait', '0', '--steps', 'waitfor #later; click #later')

    def test_selector_examples_and_text_hints_are_relevant(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><p>Alpha unrelated</p><p>Send monez</p>
<button>Send money now</button><button data-view="accounts" hidden>Hidden</button>
<button data-view="activity">Activity</button>''', encoding='utf-8')
        for action in ['click', 'hover', 'dblclick']:
            result = self.run_failure(self.folder / action, '--steps', action + ' [data-view="missing"]')
            self.assertIn('例如 ' + action + ' [data-view="activity"]', result.stderr)
            self.assertLess(result.stderr.index('data-view="activity"'), result.stderr.index('data-view="accounts"'))
        # A CSS-filtered text search misses; the text hint search covers the visible page.
        result = self.run_failure(self.folder / 'text-hint', '--steps', 'click a:has-text("Send money")')
        self.assertIn('例如 click text="Send money now"', result.stderr)
        self.assertLess(result.stderr.index('可见文字 "Send money now"'), result.stderr.index('可见文字 "Send monez"'))
        result = self.run_failure(self.folder / 'similar', '--steps', 'click text="Send monet"')
        self.assertLess(result.stderr.index('可见文字 "Send monez"'), result.stderr.index('可见文字 "Alpha unrelated"'))
        self.page.write_text('<!doctype html><link rel="icon" href="data:,"><body></body>', encoding='utf-8')
        result = self.run_failure(self.folder / 'generic', '--steps', 'hover .missing')
        self.assertIn('例如 hover .open', result.stderr)

    def test_failed_recordings_clean_temporary_frames(self):
        failed = self.folder / 'failed-record'
        self.run_failure(failed, '--record', '--steps', 'broken: click .missing', '--hold', '0')
        self.assertEqual(list(failed.glob('frames*')), [])
        failed = self.folder / 'failed-evidence'
        self.run_failure(failed, '--evidence', '--steps', 'broken: click .missing', '--steps', 'good: click #go', '--hold', '100')
        self.assertEqual(list(failed.glob('frames*')), [])
        self.assert_artifacts(failed, ('motion-good-end.jpg', 'motion-entry-end.jpg', 'report.json'))
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    def fault_env(self, drops='', stale=None):
        # Keep a real Chrome/CDP transport. Only selected responses are suppressed; accelerate
        # those watchdogs after recording the production timeout value, leaving all other timers intact.
        preload = self.folder / 'fault.mjs'
        journal = self.folder / 'fault.jsonl'
        preload.write_text('''import {appendFileSync,readFileSync,existsSync} from 'node:fs';
const originalTimer=globalThis.setTimeout;let watchdog;
globalThis.setTimeout=(callback,delay,...args)=>{const timer=originalTimer(callback,delay,...args);if(delay>=90000)watchdog={callback,delay,timer};return timer};
const previous=existsSync(process.env.SHOOT_TEST_JOURNAL)?readFileSync(process.env.SHOOT_TEST_JOURNAL,'utf8').trim().split('\\n').filter(Boolean).map(JSON.parse):[];
const Native=globalThis.WebSocket;let captures=previous.filter(row=>'capture' in row).length,connections=0;
const drops=new Set((process.env.SHOOT_TEST_DROPS||'').split(',').map(Number));
const write=row=>appendFileSync(process.env.SHOOT_TEST_JOURNAL,JSON.stringify(row)+'\\n');
globalThis.WebSocket=class extends Native {
 constructor(...args){super(...args);write({connection:++connections});
   const substituted=new WeakSet();
   this.addEventListener('message',event=>{
    if(substituted.has(event)||!process.env.SHOOT_TEST_STALE)return;
    const msg=JSON.parse(event.data);
    if(msg.method!=='Page.screencastFrame')return;
    event.stopImmediatePropagation();msg.params.data=readFileSync(process.env.SHOOT_TEST_STALE).toString('base64');
    const replacement=new MessageEvent('message',{data:JSON.stringify(msg)});substituted.add(replacement);this.dispatchEvent(replacement);
   });
 }
 send(data){const msg=JSON.parse(data);if(msg.method==='Page.captureScreenshot'){
   write({capture:++captures,timeout:watchdog.delay});
   if(drops.has(captures)){clearTimeout(watchdog.timer);originalTimer(watchdog.callback,100);return;}
 }return super.send(data)}
};''', encoding='utf-8')
        return dict(self.env, NODE_OPTIONS='--import=' + preload.as_uri(), SHOOT_TEST_DROPS=drops,
                    SHOOT_TEST_JOURNAL=str(journal), **({'SHOOT_TEST_STALE': str(stale)} if stale else {})), journal

    def transport_fault_env(self, mode, always=False):
        preload = self.folder / 'transport-fault.mjs'
        journal = self.folder / 'transport-fault.jsonl'
        preload.write_text('''import {appendFileSync,readFileSync,existsSync} from 'node:fs';
const path=process.env.SHOOT_TEST_TRANSPORT_JOURNAL,mode=process.env.SHOOT_TEST_TRANSPORT;
const rows=()=>existsSync(path)?readFileSync(path,'utf8').trim().split('\\n').filter(Boolean).map(JSON.parse):[];
const write=row=>appendFileSync(path,JSON.stringify(row)+'\\n');
const fault=()=>process.env.SHOOT_TEST_ALWAYS==='1'||!rows().some(row=>row.fault);
const original=globalThis.setTimeout;let watchdog;
globalThis.setTimeout=(callback,delay,...args)=>{
 const stage=delay===45000||delay===90000?'launch':null;
 if(mode==='launch'&&stage){write({stage,timeout:delay});if(fault()){write({fault:mode});return original(callback,1000,...args)}}
 const timer=original(callback,delay,...args);
 if(delay===30000||delay===60000||delay===120000)watchdog={callback,delay,timer};
 if(mode==='connect'&&String(callback).includes('连接浏览器')&&delay>=30000){
  write({stage:'connect',timeout:delay});
  if(fault()){write({fault:mode});clearTimeout(timer);return original(callback,100,...args)}
 }
 return timer;
};
const Native=globalThis.WebSocket;
globalThis.WebSocket=class extends Native {
 // The watchdog records the fault before onopen is assigned; decide once per socket.
 constructor(...args){super(...args);this.dropOpen=mode==='connect'&&fault()}
 set onopen(callback){super.onopen=this.dropOpen?null:callback}
 send(data){const msg=JSON.parse(data);
  const selected=mode==='setup'?msg.method==='Target.createTarget':mode==='navigate'?msg.method==='Page.navigate':mode==='cdp'&&msg.method==='Runtime.evaluate'&&msg.params.expression.includes('"value":"#hang"');
  if(selected){write({stage:mode,timeout:watchdog.delay});if(fault()){write({fault:mode});clearTimeout(watchdog.timer);original(watchdog.callback,100);return}}
  return super.send(data);
 }
};''', encoding='utf-8')
        return dict(self.env, NODE_OPTIONS='--import=' + preload.as_uri(), SHOOT_TEST_TRANSPORT=mode,
                    SHOOT_TEST_ALWAYS='1' if always else '0', SHOOT_TEST_TRANSPORT_JOURNAL=str(journal)), journal

    def test_connection_and_setup_timeouts_retry_the_whole_invocation(self):
        for mode in ['connect', 'setup', 'cdp']:
            with self.subTest(mode=mode):
                env, journal = self.transport_fault_env(mode)
                journal.unlink(missing_ok=True)
                self.page.write_text('''<!doctype html><link rel="icon" href="data:,">
<button id="hang">Ready</button><script>const query=new URLSearchParams(location.search);if(query.get('state')!=='done'||query.get('extra')!=='1')console.error(location.search);</script>''', encoding='utf-8')
                output = self.folder / mode
                result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--size', '800x600',
                                         '--states', 'done', '--query', 'extra=1', '--zoom', '2', '--timeout-scale', '2',
                                         '--steps', 'hover: hover #hang; wait450'], cwd=ROOT, env=env,
                                        capture_output=True, text=True, timeout=30, encoding='utf-8')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(result.stderr.count('正在重试一次'), 1)
                self.assertIn('--timeout-scale 4', result.stderr)
                events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
                self.assertEqual([row['timeout'] for row in events if row.get('stage') == mode], [60000, 120000])
                report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
                self.assertEqual([row['file'] for row in report], ['done-hover-@2x.png'])
                self.assertEqual(report[0]['size'], '800x600')
                self.assertEqual(report[0]['issues'], [])
                self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    def test_persistent_startup_connection_and_setup_timeouts_stop_after_one_retry(self):
        for mode in (['launch'] if sys.platform != 'win32' else []) + ['connect', 'setup']:
            with self.subTest(mode=mode):
                env, journal = self.transport_fault_env(mode, always=True)
                journal.unlink(missing_ok=True)
                if mode == 'launch':
                    wrapper = self.folder / 'never-ready'
                    wrapper.write_text('#!/bin/sh\nexec sleep 60\n', encoding='utf-8')
                    wrapper.chmod(0o755)
                    env['CHROME_PATH'] = str(wrapper)
                result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(self.folder / mode)],
                                        cwd=ROOT, env=env, capture_output=True, text=True, timeout=20, encoding='utf-8')
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertEqual(result.stderr.count('正在重试一次'), 1)
                events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
                self.assertEqual([row['timeout'] for row in events if row.get('stage') == mode],
                                 [45000, 90000] if mode == 'launch' else [30000, 60000])
                self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    def test_screenshot_timeout_reopens_and_retries_once(self):
        env, journal = self.fault_env('1')
        output = self.folder / 'screenshot-retry'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--timeout-scale', '2'],
                                cwd=ROOT, env=env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(sum('connection' in row for row in events), 2)
        self.assertEqual([row['timeout'] for row in events if 'capture' in row], [180000, 360000])
        self.assertIn('正在重试一次', result.stderr)
        self.assertIn('--timeout-scale 4', result.stderr)
        self.assertEqual(len(json.loads((output / 'report.json').read_text(encoding='utf-8'))), 1)
        self.assert_artifacts(output, ('page.png', 'report.json'))
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    def test_masked_screenshot_timeout_replays_state_and_finishes_batch(self):
        env, journal = self.fault_env('2')
        output = self.folder / 'masked-retry'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--states', 'a,b', '--mask'],
                                cwd=ROOT, env=env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('[4/4]', result.stderr)
        self.assertIn('--mask', result.stderr)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual([entry['file'] for entry in report], ['a.png', 'b.png'])
        self.assertEqual([entry['issues'] for entry in report], [[], []])
        self.assert_artifacts(output, ('a.png', 'a-masked.png', 'b.png', 'b-masked.png'))
        self.assertNotEqual((output / 'a.png').read_bytes(), (output / 'a-masked.png').read_bytes())
        self.assertNotEqual((output / 'a-masked.png').read_bytes(), (output / 'b-masked.png').read_bytes())
        events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(sum('connection' in row for row in events), 2)
        # A full rerun captures the first plain image again, rather than only retrying the mask.
        self.assertEqual([row['timeout'] for row in events if 'capture' in row], [90000, 90000, 180000, 180000, 180000, 180000])
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed for evidence')
    def test_second_screenshot_timeout_marks_item_failed_and_continues_evidence(self):
        env, journal = self.fault_env('1,2')
        output = self.folder / 'screenshot-failed-evidence'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--evidence',
                                 '--hold', '100', '--steps', 'toggle: click #go'],
                                cwd=ROOT, env=env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertTrue(report[0]['failed'])
        self.assertIn('Page.captureScreenshot 180 秒', report[0]['issues'][-1])
        self.assertFalse(any(row['file'] == 'browser' for row in report))
        self.assertTrue(any(row['file'] == 'motion-probe-toggle' for row in report))
        self.assert_artifacts(output, ('page-@2x.png', 'record-entry.mp4', 'record-toggle.mp4', 'report.json'))
        self.assertIn('[5/5]', result.stderr)
        self.assertNotRegex(result.stdout, r'\[\d+/\d+\]')
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    def test_screenshot_retry_cannot_reopen_browser_aborts(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX browser wrapper')
        import shlex
        env, _ = self.fault_env('1')
        wrapper = self.folder / 'cannot-reopen'
        marker = self.folder / 'launched'
        wrapper.write_text('#!/bin/sh\nif [ -f ' + shlex.quote(str(marker)) + ' ]; then exit 1; fi\n'
                           'touch ' + shlex.quote(str(marker)) + '\nexec ' + shlex.quote(self.browser) + ' "$@"\n', encoding='utf-8')
        wrapper.chmod(0o755)
        output = self.folder / 'restart-failed'
        watchlog = self.folder / 'watch-retry.jsonl'; watchlog.write_text('', encoding='utf-8')
        preload = self.folder / 'handoff-watchdog2.mjs'; preload.write_text(HANDOFF_WATCHDOG, encoding='utf-8')
        retry_env = dict(env, CHROME_PATH=str(wrapper), NODE_OPTIONS=env.get('NODE_OPTIONS','') + ' --import=' + preload.as_uri(), SHOOT_TEST_WATCHLOG=str(watchlog))
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--evidence'],
                                cwd=ROOT, env=retry_env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('浏览器启动失败', result.stderr)
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(report[-1]['file'], 'browser')
        self.assertEqual(list(output.glob('record*.mp4')), [])
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])
        watch_rows = [json.loads(line) for line in watchlog.read_text(encoding='utf-8').splitlines() if line.strip()]
        self.assertEqual([r[1] for r in watch_rows], [20000])

    @unittest.skipUnless(shutil.which('ffmpeg'), 'ffmpeg is needed to inspect recording')
    def test_stale_screencast_warns_preserves_stream_and_appends_screenshot(self):
        self.page.write_text('<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><style>body{margin:0;background:#182838}'
                             '#box{position:absolute;left:60px;top:40px;width:240px;height:160px;border:4px solid #ffff00}</style><div id="box"></div>', encoding='utf-8')
        stale = self.folder / 'stale.jpg'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i',
                        'color=c=0x182838:s=390x844,drawbox=x=60:y=40:w=248:h=168:color=yellow:t=4,'
                        'drawbox=x=304:y=44:w=4:h=160:color=0x182838:t=fill',
                        '-frames:v', '1', str(stale)], check=True, capture_output=True, timeout=10)
        env, _ = self.fault_env(stale=stale)
        output = self.folder / 'stale-stream'
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--record', '--hold', '100'],
                                cwd=ROOT, env=env, capture_output=True, text=True, timeout=90, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        entry = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(entry['consistency']['status'], 'mismatch')
        self.assertIn('可能没拍全', entry['warnings'][0])
        self.assertIn('静止终态以 motion-end.jpg 为准', result.stdout)
        self.assertEqual((output / 'record-stream-end.jpg').read_bytes(), stale.read_bytes())
        self.assertLess(entry['consistency']['pixelRatio'], .005, 'A thin missing border must survive whole-viewport dilution')
        self.assertGreater(self.frame_pixel(output / 'motion-end.jpg', 306, 80)[1], 220)
        last = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.04', '-i', str(output / 'record.mp4'),
                               '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-vf', 'format=rgb24,crop=1:1:306:80', '-'],
                              capture_output=True, timeout=10)
        self.assertEqual(last.returncode, 0, last.stderr)
        self.assertGreater(last.stdout[1], 220)
        self.assertEqual(list(output.glob('frames*')), [])

    def test_cdp_request_times_out_in_current_step(self):
        import time
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><button id="prepare">Prepare</button><button id="hang">Hang</button>
<script>document.querySelector('#prepare').onclick=()=>{document.querySelector('#hang').getBoundingClientRect=()=>{while(true){}}};</script>''', encoding='utf-8')
        output = self.folder / 'cdp-timeout'
        start = time.monotonic()
        env, journal = self.transport_fault_env('cdp', always=True)
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--size', 'desktop',
                                 '--steps', 'click #prepare; click #hang'], cwd=ROOT, env=env,
                                capture_output=True, text=True, timeout=20, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        elapsed = time.monotonic() - start
        self.assertIn('第 2 步「click #hang」', result.stderr)
        self.assertIn('CDP Runtime.evaluate 30 秒内没有响应', result.stderr)
        self.assertIn('CDP Runtime.evaluate 60 秒内没有响应', result.stderr)
        self.assertEqual(result.stderr.count('正在重试一次'), 1)
        events = [json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
        self.assertEqual([row['timeout'] for row in events if row.get('stage') == 'cdp'], [30000, 60000])
        self.assertLess(elapsed, 20)
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])
        self.assertTrue(any(r.get('failed') for r in json.loads((output / 'report.json').read_text(encoding='utf-8'))))

    def test_browser_disconnect_interrupts_steps_and_cleans_frames(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX browser kill wrapper')
        import http.server
        import shlex
        import signal
        import threading
        import time
        pid_file = self.folder / 'chrome.pid'
        wrapper = self.folder / 'chrome-kill-wrapper'
        wrapper.write_text('#!/bin/sh\necho $$ > ' + shlex.quote(str(pid_file)) + '\nexec ' + shlex.quote(self.browser) + ' "$@"\n', encoding='utf-8')
        wrapper.chmod(0o755)

        class KillHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(handler):
                handler.send_response(200)
                handler.end_headers()
                handler.wfile.write(b'ok')
                os.kill(int(pid_file.read_text(encoding='utf-8').strip()), signal.SIGKILL)

            def log_message(*args):
                pass

        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), KillHandler)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.page.write_text(f'''<!doctype html><link rel="icon" href="data:,"><button id="kill">Kill</button>
<script>document.querySelector('#kill').onclick=()=>setTimeout(()=>fetch('http://127.0.0.1:{server.server_port}/kill'),250);</script>''', encoding='utf-8')
        output = self.folder / 'disconnect'
        start = time.monotonic()
        result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--record', '--hold', '100',
                                 '--steps', 'disconnect: click #kill; wait 60000'], cwd=ROOT,
                                env=dict(self.env, CHROME_PATH=str(wrapper)), capture_output=True, text=True, timeout=15, encoding='utf-8')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('第 2 步「wait 60000」', result.stderr)
        self.assertIn('浏览器连接意外断开', result.stderr)
        self.assertLess(time.monotonic() - start, 10)
        self.assertEqual(list(output.glob('frames*')), [])
        self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])

    def test_deduplicated_states_sizes_zooms_and_filename_collisions(self):
        output = self.folder / 'deduplicated'
        result = self.shoot(output, '--states', 'a,a,b,a', '--size', 'desktop,1440x900,phone,mobile', '--zoom', '1,1.0')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(len(report), 4)
        for message in ['状态 已去重', '尺寸 已去重', '倍数 已去重']:
            self.assertIn(message, result.stdout)
        output = self.folder / 'group-collision'
        result = self.shoot(output, '--states', 'a,a-b', '--steps', 'b-c: wait 0', '--steps', 'c: wait 0')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        self.assertEqual(len(set(r['file'] for r in report)), 4)
        self.assert_artifacts(output, ('a-b-c.png', 'a-b-c-2.png'))
        self.assertIn('文件名冲突，已区分', result.stdout)
        output = self.folder / 'variant-collision'
        self.shoot(output, '--states', 'a,a-masked,sheet', '--mask', '--sheet')
        self.assert_artifacts(output, ('a.png', 'a-masked.png', 'a-masked-2.png', 'a-masked-2-masked.png',
                                       'sheet.png', 'sheet-masked.png', 'sheet-2.png', 'sheet-2-masked.png'))
        self.assertEqual(len(list(output.glob('*.png'))), 8)

    def test_screenshots_wait_for_finite_animations_and_transitions(self):
        self.page.write_text('''<!doctype html><link rel="icon" href="data:,"><style>
@keyframes enter{from{opacity:0;transform:translateY(40px)}to{opacity:1;transform:none}}
#box{animation:enter .7s both;transition:margin-left .6s;margin-left:0}
</style><button id="go">Go</button><div id="box">Ready</div><script>
document.querySelector('#go').onclick=()=>document.querySelector('#box').style.marginLeft='100px';
const capture=()=>{
const s=getComputedStyle(document.querySelector('#box'));
if(s.opacity!=='1'||parseFloat(s.marginLeft)<99)console.error('captured-during-motion');
};
// Screenshot checks read document.images; inspect its computed styles at that moment.
Object.defineProperty(document,'images',{get(){capture();return []}});
</script>''', encoding='utf-8')
        output = self.folder / 'settled'
        self.shoot(output, '--wait', '0', '--steps', 'click #go')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertEqual(report['issues'], [])
        self.assertGreater(report['animationWaitMs'], 600)
        self.assertLessEqual(report['animationWaitMs'], 2000)

    def test_screenshot_animation_wait_is_capped_and_skips_infinite(self):
        for duration, expected_wait in [('60s', True), ('60s infinite', False)]:
            with self.subTest(duration=duration):
                self.page.write_text(f'''<!doctype html><link rel="icon" href="data:,"><style>
@keyframes slow{{from{{transform:translateX(0)}}to{{transform:translateX(100px)}}}}
div{{animation:slow {duration}}}</style><div>Ready</div>''', encoding='utf-8')
                output = self.folder / ('finite-cap' if expected_wait else 'infinite')
                self.shoot(output, '--wait', '0')
                waited = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]['animationWaitMs']
                if expected_wait:
                    self.assertGreaterEqual(waited, 1950)
                    self.assertLessEqual(waited, 2000)
                else:
                    self.assertEqual(waited, 0)
        # Recording and motion probing continue to observe the animation from the original timing.
        output = self.folder / 'record-unsettled'
        self.shoot(output, '--wait', '0', '--record', '--entry', '--hold', '100')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertNotIn('animationWaitMs', report)
        self.shoot(self.folder / 'motion-unsettled', '--wait', '0', '--motion')
        report = json.loads((self.folder / 'motion-unsettled/report.json').read_text(encoding='utf-8'))[0]
        self.assertNotIn('animationWaitMs', report)


    def test_disconnect_during_encoding_exits_without_waiting_for_encoder(self):
        if sys.platform == 'win32':
            self.skipTest('POSIX browser and encoder wrappers')
        import shlex
        import signal
        import threading
        import time
        browser_pid = self.folder / 'browser.pid'
        wrapper = self.folder / 'chrome-encoder-wrapper'
        wrapper.write_text('#!/bin/sh\necho $$ > ' + shlex.quote(str(browser_pid)) + '\nexec ' + shlex.quote(self.browser) + ' "$@"\n', encoding='utf-8')
        wrapper.chmod(0o755)
        encoder_ready = self.folder / 'encoder-ready'
        fake_bin = self.folder / 'bin'
        fake_bin.mkdir()
        encoder = fake_bin / 'ffmpeg'
        encoder.write_text('#!/bin/sh\nif [ "$1" = "-version" ]; then exit 0; fi\n'
                           'touch ' + shlex.quote(str(encoder_ready)) + '\nexec sleep 60\n', encoding='utf-8')
        encoder.chmod(0o755)
        stop = threading.Event()

        def disconnect():
            while not stop.wait(.02):
                if encoder_ready.exists():
                    os.kill(int(browser_pid.read_text(encoding='utf-8')), signal.SIGKILL)
                    return

        thread = threading.Thread(target=disconnect, daemon=True)
        thread.start()
        try:
            output = self.folder / 'encoder-disconnect'
            start = time.monotonic()
            result = subprocess.run([NODE, str(SCRIPT), str(self.page), '--out', str(output), '--record', '--hold', '100'],
                                    cwd=ROOT, env=dict(self.env, CHROME_PATH=str(wrapper), PATH=str(fake_bin) + os.pathsep + os.environ['PATH']),
                                    capture_output=True, text=True, timeout=15, encoding='utf-8')
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertTrue(encoder_ready.exists())
            self.assertIn('浏览器连接意外断开', result.stderr)
            self.assertLess(time.monotonic() - start, 10)
            self.assertEqual(list(output.glob('frames*')), [])
            self.assertEqual(list(self.profile_root.glob('oil-shoot-*')), [])
        finally:
            stop.set()
            thread.join(1)

    def test_unicode_group_names_are_safe_unique_and_report_original_labels(self):
        dry_run = subprocess.run([NODE, str(SCRIPT), str(self.page), '--dry-run', '--steps', '编辑并保存: click .save'],
                                 cwd=ROOT, capture_output=True, text=True, timeout=10, encoding='utf-8')
        self.assertEqual(dry_run.returncode, 0, dry_run.stderr)
        parsed = json.loads(dry_run.stdout)
        self.assertEqual(parsed['groups'][0]['name'], '编辑并保存')
        self.assertEqual(parsed['groups'][0]['reportName'], '编辑并保存')
        self.assertEqual(parsed['groups'][0]['id'], '编辑并保存')

        output = self.folder / 'unicode-groups'
        self.shoot(output, '--steps', '甲/乙: click #go', '--steps', '甲:乙: click #go')
        report = json.loads((output / 'report.json').read_text(encoding='utf-8'))
        shots = [entry for entry in report if entry.get('group')]
        self.assertEqual([entry['group'] for entry in shots], ['甲/乙', '甲:乙'])
        self.assertTrue((output / 'page-甲-乙.png').is_file())
        self.assertTrue((output / 'page-甲-乙-2.png').is_file())
        help_text = subprocess.run([NODE, str(SCRIPT), '--help'], capture_output=True, text=True,
                                   timeout=10, encoding='utf-8').stdout
        self.assertIn('编辑并保存', help_text)

    def test_motion_no_steps_explains_interaction_probe(self):
        self.page.write_text('''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<style>html,body{margin:0;height:100%;overflow:hidden}</style></head><body><button>Open</button></body></html>''', encoding='utf-8')
        output = self.folder / 'motion-interaction-hint'
        self.shoot(output, '--motion')
        probe = json.loads((output / 'report.json').read_text(encoding='utf-8'))[0]
        self.assertTrue(any('--steps' in issue and '交互动效' in issue for issue in probe['issues']))


class ShootSpeedOptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not NODE:
            raise unittest.SkipTest("Node 22+ is not installed")
        cls.browser = find_browser()
        if not cls.browser:
            raise unittest.SkipTest("Chrome, Chromium or Edge is not installed")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="oil-shoot-speed-")
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.profile_root = self.folder / "profiles"
        self.profile_root.mkdir()
        self.env = dict(os.environ, CHROME_PATH=self.browser, TMPDIR=str(self.profile_root),
                        TMP=str(self.profile_root), TEMP=str(self.profile_root))
        self.page = self.folder / "sample.html"
        self.page.write_text('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">
<style>body{margin:0;background:#fff;color:#111;font:16px/1.6 sans-serif}section{height:1100px;padding:32px}</style>
</head><body><section><h1>首屏标题</h1><p>这是一段正文用于验证视口与整页截图。</p></section><section><h2>第二屏</h2></section></body></html>''', encoding="utf-8")

    def run_cli(self, *args, timeout=90):
        return subprocess.run([NODE, str(SCRIPT), *args], cwd=ROOT, env=self.env,
                              capture_output=True, text=True, timeout=timeout, encoding="utf-8")

    def test_size_colon_full_concurrent_determinism_and_rejected_legacy_flags(self):
        import struct
        out_colon = self.folder / "colon-full"
        r_c = self.run_cli(str(self.page), "--size", "desktop,desktop:full,mobile", "--out", str(out_colon))
        self.assertEqual(r_c.returncode, 0, r_c.stdout + r_c.stderr)
        rep_c = json.loads((out_colon / "report.json").read_text(encoding="utf-8"))
        self.assertEqual([e["file"] for e in rep_c], ["page-1440x900.png", "page-1440x900-full.png", "page-390x844.png"])
        self.assertEqual([bool(e.get("full")) for e in rep_c], [False, True, False])
        _, h_vp = struct.unpack(">II", (out_colon / "page-1440x900.png").read_bytes()[16:24])
        _, h_full = struct.unpack(">II", (out_colon / "page-1440x900-full.png").read_bytes()[16:24])
        self.assertEqual(h_vp, 900)
        self.assertGreaterEqual(h_full, 2200)
        self.assertEqual(list(self.profile_root.glob("oil-shoot-*")), [])

        # 多目标并发与串行输出顺序 100% 确定一致
        pages = []
        for idx, name in enumerate(["alpha", "beta", "gamma"]):
            p = self.folder / f"{name}.html"
            p.write_text(f'<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><h1>{name} {idx}</h1>', encoding="utf-8")
            pages.append(str(p))
        out_par, out_seq = self.folder / "multi-par", self.folder / "multi-seq"
        r_par = self.run_cli(*pages, "--size", "desktop,mobile", "--concurrency", "4", "--out", str(out_par))
        r_seq = self.run_cli(*pages, "--size", "desktop,mobile", "--concurrency", "1", "--out", str(out_seq))
        self.assertEqual(r_par.returncode, 0, r_par.stdout + r_par.stderr)
        self.assertEqual(r_seq.returncode, 0, r_seq.stdout + r_seq.stderr)
        rep_par = json.loads((out_par / "report.json").read_text(encoding="utf-8"))
        rep_seq = json.loads((out_seq / "report.json").read_text(encoding="utf-8"))
        self.assertEqual([e["file"] for e in rep_par], [e["file"] for e in rep_seq])
        self.assertEqual(rep_par[-1]["file"], "sheet.png")
        self.assertEqual([it["label"] for it in rep_par[-1]["items"]], [it["label"] for it in rep_seq[-1]["items"]])

        # 已删除的冗余参数应明确报错拒绝
        for bad in (["--fast"], ["--with-full"], ["--no-daemon"], ["--keep-alive", "10"], ["--stop-daemon"], ["--format", "webp"], ["--quality", "80"]):
            res = self.run_cli(str(self.page), "--dry-run", *bad)
            self.assertNotEqual(res.returncode, 0, f"deleted flag {bad} was unexpectedly accepted")

    def test_review_pack_webp_bounds_and_size(self):
        rich = self.folder / "rich.html"
        blocks = "".join(
            f'<div style="height:280px;background:linear-gradient({(i*37)%360}deg,hsl({(i*41)%360},55%,45%),hsl({(i*73)%360},45%,25%));color:#fff;padding:24px;font:24px sans-serif">区块 {i}</div>'
            for i in range(12)
        )
        rich.write_text(f'<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><body style="margin:0">{blocks}</body>', encoding="utf-8")
        out_dir = self.folder / "review-pack"
        r = self.run_cli(str(rich), "--size", "desktop,desktop:full", "--review-pack", "--out", str(out_dir))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        png_full = out_dir / "page-full.png"
        rev_full = out_dir / "page-full-review.webp"
        self.assertTrue(png_full.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(rev_full.read_bytes()[:4], b"RIFF")
        self.assertEqual(rev_full.read_bytes()[8:12], b"WEBP")
        self.assertLess(rev_full.stat().st_size, png_full.stat().st_size)
        rep = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
        rev_meta = next(e["review"] for e in rep if e["file"] == "page-full.png")
        self.assertLessEqual(max(rev_meta["width"], rev_meta["height"]), 1600)
        self.assertEqual(rev_meta["file"], "page-full-review.webp")
        self.assertEqual(rev_meta["bytes"], rev_full.stat().st_size)

    def test_font_wait_cap_prevents_stalling_on_slow_font(self):
        import http.server
        import threading
        import time

        class SlowFontHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(handler):
                if handler.path == "/slow.woff2":
                    time.sleep(5)
                    try:
                        handler.send_response(404)
                        handler.end_headers()
                    except OSError:
                        pass
                    return
                body = b'''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<style>@font-face{font-family:SlowFont;src:url(/slow.woff2) format('woff2')}body{font-family:SlowFont,sans-serif;color:#111;background:#fff}</style>
<h1>Font timeout test</h1>'''
                handler.send_response(200)
                handler.send_header("Content-Type", "text/html; charset=utf-8")
                handler.send_header("Content-Length", str(len(body)))
                handler.end_headers()
                handler.wfile.write(body)
            def log_message(handler, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), SlowFontHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            t0 = time.monotonic()
            r = self.run_cli(f"http://127.0.0.1:{server.server_port}/", "--size", "mobile", "--font-wait", "300", "--out", str(self.folder / "font-cap"))
            elapsed = time.monotonic() - t0
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertLess(elapsed, 4.0, f"font-wait cap did not prevent slow font stall: {elapsed:.2f}s")
        finally:
            server.shutdown()
            server.server_close()

    def test_default_fast_settle_and_lint_issues_equivalence(self):
        # 同时植入运行中有限动画与 4 类真实缺陷（低对比度、横向溢出、静态 opacity:0 停透明、边框堆砌）
        defect_page = self.folder / "defects.html"
        defect_page.write_text('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">
<style>
@keyframes enter{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
body{margin:0;background:#fff;color:#111;font:15px/1.6 sans-serif}
.anim-box{animation:enter .7s both;transition:margin-left .6s;margin-left:0}
.overflow{width:2200px;height:20px;background:#222}
.low-contrast{color:#d0d0d0;background:#ffffff;font-size:13px;padding:8px}
.stuck-block{opacity:0;width:240px;height:40px;font-size:16px}
.grid{display:flex;gap:12px;padding:16px}
.box{width:180px;height:90px;border:1px solid #333;padding:12px;box-sizing:border-box}
</style></head><body>
<button id="go">Go</button><div class="anim-box" id="anim">动画终态内容</div>
<div class="overflow">溢出条</div>
<p class="low-contrast">这是一段对比度严重不达标的小字</p>
<div class="stuck-block">首屏停在透明的内容</div>
<div class="grid"><div class="box">卡片一</div><div class="box">卡片二</div><div class="box">卡片三</div></div>
<script>
document.querySelector('#go').onclick=()=>document.querySelector('#anim').style.marginLeft='100px';
Object.defineProperty(document,'images',{get(){
  const s=getComputedStyle(document.querySelector('#anim'));
  if(s.opacity!=='1'||parseFloat(s.marginLeft)<99)console.error('captured-during-motion');
  return [];
}});
</script></body></html>''', encoding="utf-8")

        out_explicit = self.folder / "eq-explicit"
        out_default = self.folder / "eq-default"
        out_multi = self.folder / "eq-multi"
        self.assertEqual(self.run_cli(str(defect_page), "--size", "desktop", "--wait", "400", "--concurrency", "1", "--steps", "click #go", "--out", str(out_explicit)).returncode, 0)
        self.assertEqual(self.run_cli(str(defect_page), "--size", "desktop", "--steps", "click #go", "--out", str(out_default)).returncode, 0)
        self.assertEqual(self.run_cli(str(defect_page), "--size", "desktop,desktop:full,mobile", "--steps", "click #go", "--out", str(out_multi)).returncode, 0)

        rep_explicit = json.loads((out_explicit / "report.json").read_text(encoding="utf-8"))[0]
        rep_default = json.loads((out_default / "report.json").read_text(encoding="utf-8"))[0]
        rep_multi_desktop = next(e for e in json.loads((out_multi / "report.json").read_text(encoding="utf-8")) if e["file"] == "page-1440x900.png")

        # 默认静态快结算应立即结算有限动画（animationWaitMs == 0），且动画已到终态（无 captured-during-motion）
        self.assertEqual(rep_default["animationWaitMs"], 0)
        self.assertFalse(any("captured-during-motion" in i for i in rep_default["issues"]), rep_default["issues"])

        base_rules = {item["rule"]: item["count"] for item in rep_explicit["lint"]}
        default_rules = {item["rule"]: item["count"] for item in rep_default["lint"]}
        multi_rules = {item["rule"]: item["count"] for item in rep_multi_desktop["lint"]}
        for expected_rule in ("contrastLow", "stuck", "boxedGroups"):
            self.assertIn(expected_rule, base_rules)
        self.assertTrue(any("横向溢出" in issue for issue in rep_explicit["issues"]))
        self.assertEqual(rep_default["issues"], rep_explicit["issues"])
        self.assertEqual(rep_multi_desktop["issues"], rep_explicit["issues"])
        self.assertEqual(default_rules, base_rules)
        self.assertEqual(multi_rules, base_rules)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg is needed for WebP pixel checks")
    def test_review_pack_preserves_scrolled_viewport(self):
        scroll_page = self.folder / "scrolled.html"
        scroll_page.write_text('''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<style>body{margin:0}div{height:1000px}</style>
<div style="background:#ff0000">TOP</div>
<div style="background:#0000ff">MID</div>
<div style="background:#00ff00">BOT</div>''', encoding="utf-8")

        def pixel_rgb(path, x=150, y=150):
            res = subprocess.run(
                ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"format=rgb24,crop=1:1:{x}:{y}",
                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"],
                capture_output=True, timeout=10,
            )
            self.assertEqual(res.returncode, 0, res.stderr.decode())
            self.assertEqual(len(res.stdout), 3)
            return tuple(res.stdout)

        for size in ("400x400", "1920x1080"):
            out_dir = self.folder / f"scroll-{size}"
            r = self.run_cli(str(scroll_page), "--size", size, "--steps", "scroll 1200", "--review-pack", "--out", str(out_dir))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            png_rgb = pixel_rgb(out_dir / "page.png")
            webp_rgb = pixel_rgb(out_dir / "page-review.webp")
            self.assertLess(png_rgb[0], 40, f"{size} page.png not blue: {png_rgb}")
            self.assertGreater(png_rgb[2], 200, f"{size} page.png not blue: {png_rgb}")
            self.assertLess(webp_rgb[0], 40, f"{size} page-review.webp wrong region/blank: {webp_rgb}")
            self.assertGreater(webp_rgb[2], 200, f"{size} page-review.webp wrong region/blank: {webp_rgb}")

    def test_font_wait_recovers_when_image_finishes_after_font_cap(self):
        import http.server
        import threading
        import time

        class SlowFontAndImageHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(handler):
                if handler.path == "/slow.woff2":
                    time.sleep(6)
                    try:
                        handler.send_response(404)
                        handler.end_headers()
                    except OSError:
                        pass
                    return
                if handler.path == "/img.svg":
                    time.sleep(0.25)
                    body = b'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80"><rect width="80" height="80" fill="#2563eb"/></svg>'
                    handler.send_response(200)
                    handler.send_header("Content-Type", "image/svg+xml")
                    handler.send_header("Content-Length", str(len(body)))
                    handler.end_headers()
                    handler.wfile.write(body)
                    return
                body = b'''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<style>@font-face{font-family:SlowFont2;src:url(/slow.woff2) format('woff2')}body{font-family:SlowFont2,sans-serif;color:#111;background:#fff}</style>
<h1>Font + slow image</h1><img src="/img.svg" width="80" height="80">'''
                handler.send_response(200)
                handler.send_header("Content-Type", "text/html; charset=utf-8")
                handler.send_header("Content-Length", str(len(body)))
                handler.end_headers()
                handler.wfile.write(body)

            def log_message(handler, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), SlowFontAndImageHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            out_dir = self.folder / "font-after-img"
            t0 = time.monotonic()
            r = self.run_cli(f"http://127.0.0.1:{server.server_port}/", "--size", "mobile", "--font-wait", "100", "--out", str(out_dir))
            elapsed = time.monotonic() - t0
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertLess(elapsed, 4.0, f"font-wait stalled after image completed: {elapsed:.2f}s")
            rep = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))[0]
            self.assertEqual(rep["issues"], [])
        finally:
            server.shutdown()
            server.server_close()

    def test_fast_settle_handles_chained_and_long_finite_animations(self):
        anim_page = self.folder / "chained-long-anim.html"
        anim_page.write_text('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">
<style>
@keyframes stepOne { from { opacity: 0 } to { opacity: 1 } }
@keyframes stepTwo { from { opacity: 0 } to { opacity: 1 } }
@keyframes slowIn { from { opacity: 0 } to { opacity: 1 } }
body{margin:0;background:#fff;color:#111;font:16px/1.6 sans-serif}
.a1{animation:stepOne .3s linear forwards;width:240px;height:40px}
.a2{opacity:0;width:240px;height:40px}
.a2.go{animation:stepTwo .6s linear forwards}
.slow{opacity:0;animation:slowIn 1.8s .4s linear both;width:240px;height:40px}
.real-stuck{opacity:0;width:240px;height:40px}
</style></head><body>
<div class="a1" id="a1">第一段动画内容</div>
<div class="a2" id="a2">串联二段动画内容</div>
<div class="slow" id="slow">慢速有限动画内容</div>
<div class="real-stuck">真正停在透明的内容</div>
<script>
document.getElementById('a1').addEventListener('animationend', () => document.getElementById('a2').classList.add('go'));
Object.defineProperty(document, 'images', { get() {
  if (parseFloat(getComputedStyle(document.getElementById('a2')).opacity) < 0.99) console.error('chained-anim-unfinished');
  return [];
}});
</script>
</body></html>''', encoding="utf-8")

        out_wait = self.folder / "anim-wait"
        out_default = self.folder / "anim-default"
        self.assertEqual(self.run_cli(str(anim_page), "--size", "desktop", "--wait", "400", "--out", str(out_wait)).returncode, 0)
        self.assertEqual(self.run_cli(str(anim_page), "--size", "desktop", "--out", str(out_default)).returncode, 0)

        rep_wait = json.loads((out_wait / "report.json").read_text(encoding="utf-8"))[0]
        rep_def = json.loads((out_default / "report.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(rep_wait["issues"], [])
        self.assertEqual(rep_def["issues"], [], f"chained animation was not settled: {rep_def['issues']}")
        stuck_wait = next(i for i in rep_wait["lint"] if i["rule"] == "stuck")
        stuck_def = next(i for i in rep_def["lint"] if i["rule"] == "stuck")
        self.assertEqual(stuck_wait["count"], 1)
        self.assertEqual(stuck_def["count"], 1, f"false positive stuck on animated elements: {stuck_def}")
        self.assertIn("real-stuck", stuck_def["examples"][0])

    def test_concurrent_sessions_isolate_errors_and_storage(self):
        err_page = self.folder / "err.html"
        ok_page = self.folder / "ok.html"
        err_page.write_text('''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<h1>Err</h1><img src="missing.png"><script>console.error("ERR_ONLY"); setTimeout(() => { throw new Error("BOOM_ONLY"); }, 10);</script>''', encoding="utf-8")
        ok_page.write_text('''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<h1>Clean</h1>''', encoding="utf-8")
        out_err = self.folder / "iso-err"
        r1 = self.run_cli(str(err_page), str(ok_page), "--size", "desktop,mobile", "--concurrency", "4", "--out", str(out_err))
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        rep1 = json.loads((out_err / "report.json").read_text(encoding="utf-8"))
        for entry in rep1:
            if entry["file"].startswith("ok-"):
                self.assertEqual(entry["issues"], [], f"cross-talk leaked into clean page: {entry}")
            elif entry["file"].startswith("err-"):
                self.assertTrue(any("ERR_ONLY" in i for i in entry["issues"]), entry["issues"])
                self.assertTrue(any("BOOM_ONLY" in i for i in entry["issues"]), entry["issues"])

        # 同源多尺寸并发时，桌面与移动标签页不得共享 localStorage 导致写串台
        ls_page = self.folder / "storage.html"
        ls_page.write_text('''<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
<button id="save">Save</button><div id="out"></div>
<script>
const tag = innerWidth >= 1000 ? 'desktop' : 'mobile';
localStorage.setItem('owner', tag);
document.getElementById('save').onclick = () => {
  const seen = localStorage.getItem('owner');
  if (seen !== tag) console.error('storage-crosstalk:' + tag + '-saw-' + seen);
  document.getElementById('out').textContent = seen;
};
</script>''', encoding="utf-8")
        out_ls = self.folder / "iso-storage"
        r2 = self.run_cli(str(ls_page), "--size", "desktop,mobile", "--steps", "wait 150; click #save", "--concurrency", "4", "--out", str(out_ls))
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        rep2 = json.loads((out_ls / "report.json").read_text(encoding="utf-8"))
        for entry in rep2:
            self.assertEqual(entry["issues"], [], f"storage cross-talk between concurrent sizes: {entry}")


if __name__ == "__main__":
    unittest.main()
