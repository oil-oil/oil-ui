"""Run the oiloil CLI against a loopback server, with isolated fake credentials.

No real API calls, login state or credits are used. Filesystem faults happen after
the server has accepted a request, to exercise recovery of a charged response.
"""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import unittest
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/oiloil-image.mjs'
NODE = shutil.which('node')
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
ACCOUNT = 'https://ui.oiloil.org/account/?tab=images'
LOGIN = 'npx github:oil-oil/oil-cli login'


@unittest.skipUnless(NODE, 'Node is required')
class OiloilImageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='oil-image-test-中文 #%-')
        self.addCleanup(self.temp.cleanup)
        self.cwd = Path(self.temp.name).resolve()
        self.env = dict(os.environ)
        for key in ('OIL_TOKEN', 'OIL_API', 'OIL_IMAGE_API', 'XDG_CONFIG_HOME', 'APPDATA', 'NODE_OPTIONS'):
            self.env.pop(key, None)
        self.env.update(OIL_TOKEN='fake-test-token', XDG_CONFIG_HOME=str(self.cwd / 'config'),
                        APPDATA=str(self.cwd / 'config'), TMPDIR=str(self.cwd),
                        TMP=str(self.cwd), TEMP=str(self.cwd), OIL_API='https://ui.oiloil.org')
        self.requests = []
        self.status = 200
        self.payload = {'image': {'mime_type': 'image/png', 'data': base64.b64encode(PNG).decode()},
                        'size': '1K', 'usage': {'credits': 7, 'balance': 93}}
        self.request_status = {'request_id': 'req-test', 'state': 'completed', 'credits': 7, 'run_id': None}
        self.raw = None
        self.credits_balance = 93
        self.response_headers = {}
        self.disconnect = self.hang = self.redirect = False
        self.before_response = None
        self.release = threading.Event()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def serve(self):
                body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
                owner.requests.append({'path': self.path, 'method': self.command,
                                       'headers': dict(self.headers), 'body': json.loads(body) if body else None})
                if owner.disconnect:
                    self.connection.shutdown(socket.SHUT_RDWR)
                    self.connection.close()
                    return
                if owner.hang:
                    owner.release.wait(5)
                    return
                if owner.before_response:
                    owner.before_response()
                default = (owner.request_status if self.command == 'GET' and self.path.startswith('/v1/requests/')
                           else {'skills': {'oil-ui-pro': {'latest': '99.0.0'}}} if self.path == '/gallery/api/store/versions'
                           else {'balance': owner.credits_balance} if self.command == 'GET' else owner.payload)
                data = (owner.raw if owner.raw is not None else json.dumps(default)).encode('utf-8')
                self.send_response(307 if owner.redirect else owner.status)
                if owner.redirect:
                    self.send_header('Location', owner.base + '/redirected')
                self.send_header('Content-Type', 'application/json')
                for header_name, header_value in owner.response_headers.items():
                    self.send_header(header_name, header_value)
                self.send_header('Content-Length', len(data))
                self.end_headers()
                try:
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            do_POST = do_GET = serve

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.02}, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'
        self.env['OIL_IMAGE_API'] = self.base + '///'
        self.addCleanup(self.stop_server)

    def stop_server(self):
        self.release.set()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def call(self, *args, preload=None, script=SCRIPT):
        command = [NODE]
        if preload:
            command += ['--import', preload.as_uri()]
        result = subprocess.run([*command, str(script), *args], cwd=self.cwd, env=self.env,
                                capture_output=True, text=True, encoding='utf-8', timeout=15)
        for token in ('fake-test-token', 'config-test-token'):
            self.assertNotIn(token, result.stdout + result.stderr)
        self.assertNotIn('at async ', result.stderr)
        self.assertNotIn('file://', result.stderr)
        return result

    def evaluate(self, source):
        result = subprocess.run([NODE, '--input-type=module', '-e',
                                 f'import * as cli from {json.dumps(SCRIPT.as_uri())};\n' + source],
                                cwd=self.cwd, env=self.env, capture_output=True, text=True,
                                encoding='utf-8', timeout=15, check=True)
        return json.loads(result.stdout)

    def recovery_files(self):
        return list(self.cwd.glob('oiloil-image-*/response.json')) + list(self.cwd.glob('assets/oiloil-response-*.json'))

    def request_files(self):
        return list(self.cwd.glob('oiloil-image-*/request.json'))

    def assert_image(self, result, relative='assets/generated.png', data=PNG):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        file = self.cwd / relative
        self.assertEqual(file.read_bytes(), data)
        self.assertEqual(result.stdout, f'图片已保存到 {json.dumps(str(file), ensure_ascii=False)}；本次扣除 7 积分，剩余 93 积分。\n')

    def test_help_is_available_without_login_and_has_generic_examples(self):
        self.env.pop('OIL_TOKEN')
        for args in ((), ('--help',), ('image', '-h'), ('balance', '--help'), ('status', '--help'), ('pref', '--help')):
            result = self.call(*args)
            self.assertEqual(result.returncode, 0)
            for text in ('image', 'balance', 'status', 'pref', 'preferences.json', '幂等键', '16 的倍数', '--ref', '2 MiB', '--名字=值',
                         '250000', 'OIL_TOKEN', 'OIL_API', 'OIL_IMAGE_API', 'XDG_CONFIG_HOME', 'APPDATA',
                         LOGIN, ACCOUNT, 'medium', '退出码'):
                self.assertIn(text, result.stdout)
            for text in ('单价', '费率', '加价', 'quality <', '--quality'):
                self.assertNotIn(text, result.stdout)
        self.assertEqual(self.requests, [])

    def test_generate_uses_exact_api_contract_and_fresh_uuid(self):
        self.assert_image(self.call('image', '<图片说明>'))
        second = self.call('image', '<图片说明>')
        self.assert_image(second, 'assets/generated-1.png')
        keys = []
        for request in self.requests:
            self.assertEqual((request['method'], request['path']), ('POST', '/v1/images'))
            self.assertEqual(request['body'], {'prompt': '<图片说明>', 'size': '1K'})
            self.assertEqual(request['headers']['Authorization'], 'Bearer fake-test-token')
            self.assertEqual(request['headers']['Content-Type'], 'application/json')
            key = request['headers']['Idempotency-Key']
            self.assertEqual(UUID(key).version, 4)
            keys.append(key)
        self.assertNotEqual(*keys)
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(self.request_files(), [])

    def test_background_is_passed_through_and_auto_uses_the_server_default(self):
        for value in ('transparent', '透明', 'opaque', 'auto'):
            with self.subTest(value=value):
                result = self.call('image', '<说明>', '--background', value)
                self.assertEqual(result.returncode, 0, result.stderr)
                body = self.requests[-1]['body']
                if value == 'auto':
                    self.assertNotIn('background', body)
                else:
                    self.assertEqual(body['background'], 'transparent' if value == '透明' else value)

    def test_balance_sends_get_without_body_or_idempotency_key(self):
        result = self.call('balance')
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, 'oiloil 余额：93 积分。\n', ''))
        request = self.requests[0]
        self.assertEqual((request['path'], request['method'], request['body']), ('/v1/credits', 'GET', None))
        self.assertNotIn('Idempotency-Key', request['headers'])
        self.assertEqual(self.recovery_files(), [])

    def test_status_queries_the_original_idempotency_key(self):
        key = '00000000-0000-4000-8000-000000000000'
        result = self.call('status', key)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, '原请求状态：completed；请求编号：req-test；已结算 7 积分。原图已过期或该请求早于结果恢复功能，无法通过 status 取回。\n', ''))
        request = self.requests[0]
        self.assertEqual((request['path'], request['method'], request['body']),
                         (f'/v1/requests/{key}?endpoint=images', 'GET', None))
        self.assertNotIn('Idempotency-Key', request['headers'])
        self.request_status.update(state='failed', credits=0)
        result = self.call('status', key)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('failed', result.stdout)
        self.assertIn('新的幂等键', result.stdout)

    def test_status_recovers_completed_image_after_disconnect(self):
        self.disconnect = True
        result = self.call('image', '<图片说明>', '--out', 'assets/lost.png')
        self.assertEqual(result.returncode, 6)
        self.assertIn('--out', result.stderr)
        key = self.requests[0]['headers']['Idempotency-Key']
        self.disconnect = False
        self.request_status.update(**self.payload)
        result = self.call('status', key)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('原图可恢复', result.stdout)
        self.assertFalse((self.cwd / 'assets/lost.png').exists())
        before = len(self.requests)
        self.assert_image(self.call('status', key, '--out', 'assets/lost.png'), 'assets/lost.png')
        self.assertTrue(all(request['method'] == 'GET' for request in self.requests[before:]))
        self.assertEqual(len([request for request in self.requests if request['method'] == 'POST']), 1)
        self.assertEqual(self.recovery_files(), [])
        files = self.request_files()
        self.assertEqual(len(files), 1)
        self.assertEqual(json.loads(files[0].read_text(encoding='utf-8'))['idempotency_key'], key)

    def test_completed_status_without_image_cannot_be_saved(self):
        key = '00000000-0000-4000-8000-000000000000'
        result = self.call('status', key)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('无法通过 status 取回', result.stdout)
        result = self.call('status', key, '--out', 'assets/generated.png')
        self.assertEqual(result.returncode, 7)
        self.assertIn('无法通过 status 取回', result.stderr)
        self.assertNotIn('生成响应保留', result.stderr)
        self.assertFalse((self.cwd / 'assets/generated.png').exists())
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(self.request_files(), [])

    def test_status_rejects_malformed_recoverable_response(self):
        self.request_status.update(image={'mime_type': 'image/avif', 'data': 'AAAA'},
                                   usage={'credits': 7, 'balance': 93})
        key = '00000000-0000-4000-8000-000000000000'
        result = self.call('status', key)
        self.assertEqual(result.returncode, 7)
        self.assertIn('图片格式或数据异常', result.stderr)
        self.assertFalse((self.cwd / 'assets/generated.png').exists())

    def test_gallery_and_image_api_environment_can_coexist(self):
        self.env['OIL_API'] = self.base + '/gallery'
        code = ("import importlib.util,json\n"
                f"spec=importlib.util.spec_from_file_location('check_update', {json.dumps(str(ROOT / 'scripts/check_update.py'))})\n"
                "module=importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(module)\n"
                "print(json.dumps(module.fetch('oil-ui-pro')))")
        result = subprocess.run([__import__('sys').executable, '-c', code], cwd=self.cwd, env=self.env,
                                capture_output=True, text=True, encoding='utf-8', timeout=15, check=True)
        self.assertEqual(json.loads(result.stdout), {'latest': '99.0.0', 'free': False, 'companions': []})
        self.assertEqual(self.requests[-1]['path'], '/gallery/api/store/versions')
        self.call('balance')
        self.assertEqual(self.requests[-1]['path'], '/v1/credits')

    def test_status_rejects_positive_credits_before_completion(self):
        key = '00000000-0000-4000-8000-000000000000'
        for state in ('running', 'failed'):
            with self.subTest(state=state):
                self.request_status.update(state=state, credits=7)
                result = self.call('status', key)
                self.assertEqual(result.returncode, 7, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn('未返回有效的原请求状态', result.stderr)
                self.assertNotIn('新的幂等键', result.stderr)

    def test_cli_runs_through_a_linked_skill_directory(self):
        link = self.cwd / 'linked-skill'
        try:
            link.symlink_to(ROOT, target_is_directory=True)
        except OSError as error:
            self.skipTest(f'Symlinks unavailable: {error}')
        self.assert_image(self.call('image', '<说明>', script=link / 'scripts/oiloil-image.mjs'))
        self.env['NODE_OPTIONS'] = '--preserve-symlinks-main'
        self.assert_image(self.call('image', '<说明>', script=link / 'scripts/oiloil-image.mjs'), 'assets/generated-1.png')

    def test_argument_forms_and_size_normalization(self):
        cases = [(['--size=2k', 'image', '-p', '<说明>', '-o=result.png'], '2K', '<说明>'),
                 (['image', '<第一段>', '<第二段>', '--size', '1024 X 1536'], '1024x1536', '<第一段> <第二段>'),
                 (['-s', '1024×1536', 'image', '--', '-<说明>'], '1024x1536', '-<说明>'),
                 (['image', '--', '--help'], '1K', '--help'),
                 (['image', '--prompt=<说明>', '--size=4k'], '4K', '<说明>'),
                 (['image', '<说明>', '--size=1024x640'], '1024x640', '<说明>'),
                 (['image', '<说明>', '--size=3840x2160'], '3840x2160', '<说明>')]
        for args, size, prompt in cases:
            with self.subTest(args=args):
                result = self.call(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.requests[-1]['body'], {'prompt': prompt, 'size': size})

    def test_reference_accepts_supported_content_at_limit_regardless_of_suffix(self):
        for index, (mime, data) in enumerate((('image/png', PNG), ('image/jpeg', b'\xff\xd8\xff\xe0test'),
                                             ('image/webp', b'RIFF\x04\x00\x00\x00WEBPtest'))):
            with self.subTest(mime=mime):
                file = self.cwd / f'ref-{index}.bin'
                if index == 0:
                    data += b'\0' * (2 * 1024 * 1024 - len(data))
                file.write_bytes(data)
                result = self.call('image', '<修改说明>', '--ref', str(file))
                self.assertEqual(result.returncode, 0, result.stderr)
                body = self.requests[-1]['body']
                self.assertEqual(set(body), {'prompt', 'size', 'reference_image'})
                self.assertEqual(body['reference_image'], f'data:{mime};base64,{base64.b64encode(data).decode()}')

    def test_invalid_reference_and_local_output_fail_before_request(self):
        (self.cwd / 'invalid.png').write_bytes(b'<not an image>')
        (self.cwd / 'blocked').write_text('file', encoding='utf-8')
        for args, code in ((['--ref', 'invalid.png'], 2),
                           (['--ref', 'missing.png'], 1), (['--ref', '.'], 2),
                           (['--out', 'blocked/file.png'], 1), (['--out', str(self.cwd)], 2)):
            with self.subTest(args=args):
                result = self.call('image', '<说明>', *args)
                self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(self.requests, [])

    def test_bad_arguments_never_send_a_request(self):
        valid_key = '00000000-0000-4000-8000-000000000000'
        for args in (['unknown'], ['image'], ['--size', '1K'], ['image', '<说明>', '--size=auto'],
                     ['image', '<说明>', '--size=0x1024'], ['image', '--out'],
                     ['image', '<说明>', '--size=1000x1000'], ['image', '<说明>', '--size=512x512'],
                     ['image', '<说明>', '--size=1024x1023'], ['image', '<说明>', '--size=4096x1024'],
                     ['image', '<说明>', '--size=3840x1024'], ['image', '<说明>', '--size=800x800'],
                     ['image', '<说明>', '--size=3840x2176'],
                     ['image', '<说明>', '--ref=a', '--ref=b'], ['image', '<说明>', '--quality=medium'],
                     ['image', '--prompt=a', 'b'], ['image', 'a', '--out=assets/'],
                     ['balance', '--ref=a'], ['balance', '--timeout=0'], ['balance', '--timeout=NaN'],
                     ['status'], ['status', 'not-a-key'], ['status', valid_key, 'extra'],
                     ['status', valid_key, '--ref=a']):
            with self.subTest(args=args):
                result = self.call(*args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn('--help', result.stderr)
        self.assertEqual(self.requests, [])

    def test_output_format_wins_and_existing_results_survive(self):
        assets = self.cwd / 'assets'
        assets.mkdir()
        (assets / 'result.png').write_bytes(b'existing png')
        (assets / 'result.webp').write_bytes(b'existing webp')
        self.payload['image']['mime_type'] = 'image/webp'
        self.assert_image(self.call('image', '<说明>', '--out=assets/result.png'), 'assets/result-1.webp')
        self.assertEqual((assets / 'result.png').read_bytes(), b'existing png')
        self.assertEqual((assets / 'result.webp').read_bytes(), b'existing webp')
        self.assert_image(self.call('image', '<说明>', '--out=assets/no-extension'), 'assets/no-extension.webp')

    def test_large_generated_response_does_not_overflow_base64_validation(self):
        data = PNG + b'\0' * (8 * 1024 * 1024)
        self.payload['image']['data'] = base64.b64encode(data).decode()
        self.assert_image(self.call('image', '<说明>', '--size=4K'), data=data)
        self.assertEqual(self.recovery_files(), [])

    def test_jpeg_alias_and_case_are_preserved_when_the_format_matches(self):
        self.payload['image']['mime_type'] = 'image/jpeg'
        self.assert_image(self.call('image', '<说明>', '-o', 'assets/result.JPEG'), 'assets/result.JPEG')
        self.assert_image(self.call('image', '<说明>', '-o', 'assets/result.png'), 'assets/result.jpg')

    def test_environment_token_takes_priority_and_config_api_is_ignored(self):
        config = self.cwd / 'config/oil/config.json'
        config.parent.mkdir(parents=True)
        config.write_text(json.dumps({'token': ' config-test-token ', 'api': 'http://invalid.example'}), encoding='utf-8')
        self.assertEqual(self.call('balance').returncode, 0)
        self.assertEqual(self.requests[-1]['headers']['Authorization'], 'Bearer fake-test-token')
        self.env['OIL_TOKEN'] = '  '
        for args in (('balance',), ('image', '<说明>')):
            self.assertEqual(self.call(*args).returncode, 0)
            self.assertEqual(self.requests[-1]['headers']['Authorization'], 'Bearer config-test-token')

    def test_config_locations_for_xdg_default_and_windows(self):
        cases = [[{}, 'linux', '/test-user'], [{'XDG_CONFIG_HOME': '/xdg'}, 'darwin', '/test-user'],
                 [{'APPDATA': 'C:\\roaming', 'XDG_CONFIG_HOME': 'C:\\ignored'}, 'win32', 'C:\\user'],
                 [{}, 'win32', 'C:\\user']]
        result = self.evaluate(f'console.log(JSON.stringify({json.dumps(cases)}.map(args => cli.tokenConfigPath(...args))));')
        self.assertEqual(result, ['/test-user/.config/oil/config.json', '/xdg/oil/config.json',
                                  'C:\\roaming\\oil\\config.json', 'C:\\user\\AppData\\Roaming\\oil\\config.json'])
        config = self.cwd / 'test-user/.config/oil/config.json'
        config.parent.mkdir(parents=True)
        config.write_text('{"token":"config-test-token"}', encoding='utf-8')
        # Read an explicit fake home; never inspect the user's real CLI config.
        self.assertTrue(self.evaluate(f'console.log(JSON.stringify((await cli.readOilToken({{}}, "linux", {json.dumps(str(config.parents[2]))})) === "config-test-token"));'))

    def test_skill_guides_login_before_generation(self):
        text = (ROOT / 'references/media.md').read_text(encoding='utf-8')
        self.assertIn('oiloil-image.mjs balance', text)
        self.assertIn(LOGIN, text)
        self.assertIn(ACCOUNT, text)
        self.assertIn('浏览器授权完成后继续当前任务', text)
        self.assertIn('只提示一次', text)

    def test_missing_empty_or_malformed_config_explains_login_without_requests(self):
        self.env.pop('OIL_TOKEN')
        config = self.cwd / 'config/oil/config.json'
        config.parent.mkdir(parents=True)
        for raw in (None, '{', 'null', '[]', '{}', '{"token":42}', '{"token":"  "}'):
            with self.subTest(raw=raw):
                if raw is not None:
                    config.write_text(raw, encoding='utf-8')
                for command in ('balance', 'image'):
                    result = self.call(command, *(['<说明>'] if command == 'image' else []))
                    self.assertEqual(result.returncode, 3)
                    self.assertIn('尚未登录 oiloil', result.stderr)
                    self.assertIn(LOGIN, result.stderr)
                    self.assertIn(ACCOUNT, result.stderr)
                    self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertEqual(self.requests, [])

    def test_auth_and_balance_errors_have_distinct_codes_and_no_upstream_text(self):
        for status, code, text in ((401, 5, '登录状态已失效'), (402, 4, '余额不足')):
            with self.subTest(status=status):
                self.status = status
                self.raw = '<upstream private text>'
                result = self.call('image', '<说明>')
                self.assertEqual(result.returncode, code)
                self.assertEqual(result.stdout, '')
                self.assertIn(text, result.stderr)
                self.assertIn(ACCOUNT, result.stderr)
                self.assertNotIn('upstream', result.stderr)
                self.assertEqual(len(result.stderr.splitlines()), 1)
                if status == 401:
                    self.assertIn(LOGIN, result.stderr)
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(self.recovery_files(), [])

    def test_recovery_command_quotes_literal_paths_for_the_shell(self):
        quoted = self.evaluate("""console.log(JSON.stringify({
          posix: cli.shellQuote("a$b'c", "linux"),
          powershell: cli.shellQuote("a$b'c", "win32")
        }));""")
        self.assertEqual(quoted['posix'], "'a$b'\\''c'")
        self.assertEqual(quoted['powershell'], "'a$b''c'")
        self.disconnect = True
        result = self.call('image', '<说明>', '--out', 'assets/$literal.webp')
        self.assertEqual(result.returncode, 6)
        self.assertIn(f"--out '{self.cwd.as_posix()}/assets/$literal.webp'", result.stderr)

    def test_transport_failure_preserves_the_key_for_status_without_retrying(self):
        self.disconnect = True
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 6)
        self.assertIn('无法确认本次是否扣费', result.stderr)
        self.assertIn(ACCOUNT, result.stderr)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(self.recovery_files(), [])
        key = self.requests[0]['headers']['Idempotency-Key']
        self.assertIn(f'status {key}', result.stderr)
        files = self.request_files()
        self.assertEqual(len(files), 1)
        metadata = json.loads(files[0].read_text(encoding='utf-8'))
        self.assertEqual(metadata, {'endpoint': 'images', 'idempotency_key': key})
        self.assertNotIn('<说明>', files[0].read_text(encoding='utf-8'))

        self.disconnect = False
        self.request_status.update(state='running', credits=0)
        status = self.call('status', key)
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn('running', status.stdout)
        self.assertIn('请勿重新生成', status.stdout)

        self.disconnect = True
        result = self.call('balance')
        self.assertEqual(result.returncode, 6)
        self.assertIn('暂时无法查询余额', result.stderr)

    def test_timeout_aborts_once(self):
        self.hang = True
        result = self.call('image', '<说明>', '--timeout=100')
        self.release.set()
        self.assertEqual(result.returncode, 6)
        self.assertIn('请求超时', result.stderr)
        self.assertEqual(len(self.requests), 1)

    def test_redirects_do_not_forward_token_or_resubmit(self):
        self.redirect = True
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 6)
        self.assertEqual(len(self.requests), 1)

    def test_definite_http_failures_do_not_create_paid_response_recovery(self):
        self.status = 400
        self.raw = json.dumps({'error': {'message': 'size 超出支持范围'}})
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn('size 超出支持范围', result.stderr)
        self.assertNotIn('不要重新生图', result.stderr)
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(self.request_files(), [])

        self.status = 429
        self.raw = json.dumps({'error': {'message': '今日生图请求次数已达上限（100 次/24h）'}})
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertIn('HTTP 429', result.stderr)
        self.assertIn('今日生图请求次数已达上限', result.stderr)
        self.assertNotIn('不要重新生图', result.stderr)
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(self.request_files(), [])

    def test_idempotency_conflict_retains_the_key_but_not_an_error_response(self):
        self.status = 409
        self.raw = json.dumps({'error': {'message': 'request_in_progress'}})
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 7, result.stderr)
        key = self.requests[0]['headers']['Idempotency-Key']
        self.assertIn(f'status {key}', result.stderr)
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(len(self.request_files()), 1)

    def test_bad_api_address_is_rejected_before_request(self):
        for address in ('file:///tmp/test', 'http://user:secret@localhost', self.base + '?token=secret', 'invalid'):
            self.env['OIL_IMAGE_API'] = address
            result = self.call('balance')
            self.assertEqual(result.returncode, 2)
            self.assertNotIn('secret', result.stderr)
        self.assertEqual(self.requests, [])

    def test_post_response_output_failure_saves_to_recovery_directory(self):
        def block_output():
            (self.cwd / 'assets').rmdir()
            (self.cwd / 'assets').write_text('blocked after request', encoding='utf-8')
        self.before_response = block_output
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        self.assertIn('原输出位置写入失败，已保存到备用目录', result.stdout)
        actual = json.loads(result.stdout.split('图片已保存到 ', 1)[1].split('；', 1)[0])
        self.assertEqual(Path(actual).read_bytes(), PNG)
        files = self.recovery_files()
        self.assertEqual(len(files), 1)
        self.assertEqual(json.loads(files[0].read_text(encoding='utf-8')), self.payload)

    def test_missing_usage_does_not_discard_the_image_or_response(self):
        self.payload.pop('usage')
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 7)
        self.assertEqual((self.cwd / 'assets/generated.png').read_bytes(), PNG)
        self.assertIn('图片已保存到', result.stderr)
        self.assertIn('不要重新生图', result.stderr)
        self.assertEqual(json.loads(self.recovery_files()[0].read_text(encoding='utf-8')), self.payload)

    def test_invalid_paid_response_is_preserved_verbatim(self):
        for raw in ('<malformed response>', json.dumps({'image': {'mime_type': 'image/avif', 'data': 'AAAA'}}),
                    json.dumps({'image': {'mime_type': 'constructor', 'data': 'AAAA'}}),
                    json.dumps({'image': {'mime_type': 'image/png', 'data': '!bad!'}})):
            with self.subTest(raw=raw):
                self.raw = raw
                previous = set(self.recovery_files())
                result = self.call('image', '<说明>')
                self.assertEqual(result.returncode, 7)
                files = set(self.recovery_files()) - previous
                self.assertEqual(len(files), 1)
                file = files.pop()
                self.assertEqual(file.read_text(encoding='utf-8'), raw)
                self.assertIn(json.dumps(str(file), ensure_ascii=False), result.stderr)
                self.assertIn('不要重新生图', result.stderr)

    def test_both_image_writes_failing_leave_the_received_response(self):
        shim = self.cwd / 'fail-image-writes.mjs'
        shim.write_text('''import fs from 'node:fs/promises';
const realOpen = fs.open;
fs.open = async (file, ...args) => {
  if (String(file).endsWith('.png')) throw Object.assign(new Error('fixture'), {code: 'ENOSPC'});
  return realOpen(file, ...args);
};''', encoding='utf-8')
        result = self.call('image', '<说明>', preload=shim)
        self.assertEqual(result.returncode, 8)
        files = self.recovery_files()
        self.assertEqual(len(files), 1)
        self.assertEqual(json.loads(files[0].read_text(encoding='utf-8')), self.payload)
        self.assertIn(json.dumps(str(files[0]), ensure_ascii=False), result.stderr)
        self.assertNotIn('fixture', result.stderr)
        self.assertEqual(len(self.requests), 1)

    def test_response_write_failure_uses_a_second_location(self):
        shim = self.cwd / 'fail-response-write.mjs'
        shim.write_text('''import fs from 'node:fs/promises';
const realOpen = fs.open;
fs.open = async (file, ...args) => {
  const handle = await realOpen(file, ...args);
  if (String(file).endsWith('response.json')) handle.writeFile = async () => { throw new Error('fixture'); };
  return handle;
};''', encoding='utf-8')
        self.raw = '<malformed response to preserve>'
        result = self.call('image', '<说明>', preload=shim)
        self.assertEqual(result.returncode, 7)
        backups = list(self.cwd.glob('assets/oiloil-response-*.json'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(encoding='utf-8'), self.raw)
        self.assertIn(json.dumps(str(backups[0]), ensure_ascii=False), result.stderr)

    def test_default_timeouts_match_server_budget(self):
        timeouts = self.evaluate("""console.log(JSON.stringify({
          image: cli.parseArgs(['image', '<说明>']).opts.timeout,
          balance: cli.parseArgs(['balance']).opts.timeout,
          status: cli.parseArgs(['status', '00000000-0000-4000-8000-000000000000']).opts.timeout
        }));""")
        self.assertEqual(timeouts, {'image': 250000, 'balance': 10000, 'status': 10000})

    def test_structured_5xx_known_codes_clean_up_and_never_leak_upstream(self):
        cases = [
            (504, 'timeout', 'oiloil 生成超时（HTTP 504），本次未收到图片且未扣费。请稍后重试。'),
            (502, 'upstream_error', 'oiloil 服务暂时繁忙或不可用（HTTP 502），本次未收到图片且未扣费。请稍后重试。'),
        ]
        for status, code, expected in cases:
            with self.subTest(status=status, code=code):
                before = len(self.requests)
                self.status = status
                self.raw = json.dumps({
                    'request_id': 'req_0123abcd',
                    'error': {'code': code, 'message': '<upstream secret> yir zenmux openai aigocode provider'},
                })
                result = self.call('image', '<说明>')
                self.assertEqual(result.returncode, 7)
                self.assertEqual(result.stdout, '')
                self.assertEqual(result.stderr.strip(), expected)
                for forbidden in ('请先恢复已返回的结果', '生成响应保留', 'status', 'upstream secret', 'yir', 'zenmux', 'openai', 'aigocode', 'provider'):
                    self.assertNotIn(forbidden, result.stderr)
                self.assertEqual(self.recovery_files(), [])
                self.assertEqual(self.request_files(), [])
                self.assertEqual(len(self.requests) - before, 1)

    def test_unstructured_or_unknown_5xx_keeps_status_key_without_response_file_or_leak(self):
        cases = [
            (503, json.dumps({'request_id': 'req_0123abcd', 'error': {'code': 'unavailable', 'message': '<provider detail> aigocode'}})),
            (500, json.dumps({'request_id': 'req_0123abcd', 'error': {'code': 'timeout', 'message': '<provider detail>'}})),
            (503, '<provider detail> yir zenmux openai'),
            (504, '<html><body>504 Gateway Time-out <provider detail></body></html>'),
            (504, json.dumps({'error': {'code': 'timeout', 'message': '<provider detail>'}})),
            (504, json.dumps({'request_id': 'bad-id', 'error': {'code': 'timeout', 'message': '<provider detail>'}})),
            (500, json.dumps({'request_id': 'req_0123abcd', 'error': {'code': 'internal_error', 'message': '<provider detail>'}})),
        ]
        for status, raw in cases:
            with self.subTest(status=status, raw=raw[:40]):
                before_requests = len(self.requests)
                before_files = set(self.request_files())
                self.status = status
                self.raw = raw
                result = self.call('image', '<说明>')
                self.assertEqual(result.returncode, 7)
                self.assertEqual(result.stdout, '')
                self.assertEqual(len(self.requests) - before_requests, 1)
                key = self.requests[-1]['headers']['Idempotency-Key']
                self.assertIn(f'HTTP {status}', result.stderr)
                self.assertIn('暂时无法确认本次是否扣费', result.stderr)
                self.assertIn(ACCOUNT, result.stderr)
                self.assertIn(f'status {key}', result.stderr)
                for forbidden in ('provider detail', 'yir', 'zenmux', 'openai', 'aigocode', '请先恢复已返回的结果', '生成响应保留'):
                    self.assertNotIn(forbidden, result.stderr)
                self.assertEqual(self.recovery_files(), [])
                new_request_files = set(self.request_files()) - before_files
                self.assertEqual(len(new_request_files), 1)
                metadata = json.loads(new_request_files.pop().read_text(encoding='utf-8'))
                self.assertEqual(metadata, {'endpoint': 'images', 'idempotency_key': key})

    def test_400_and_429_map_known_codes_and_redact_provider_text(self):
        self.status = 429
        self.response_headers = {'Retry-After': '30'}
        self.raw = json.dumps({
            'request_id': 'req_abcdef12',
            'error': {'code': 'rate_limit_exceeded', 'message': 'yir zenmux openai 429'},
        })
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 7)
        self.assertIn('请求过于频繁（HTTP 429）（建议 30s 后重试）', result.stderr)
        self.assertIn('未扣费', result.stderr)
        for forbidden in ('yir', 'zenmux', 'openai', '请先恢复已返回的结果'):
            self.assertNotIn(forbidden, result.stderr)
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(self.request_files(), [])

        self.response_headers = {}
        self.raw = json.dumps({
            'request_id': 'req_abcdef12',
            'error': {'code': 'cost_budget_exceeded', 'message': 'zenmux budget hit'},
        })
        result = self.call('image', '<说明>')
        self.assertEqual(result.returncode, 7)
        self.assertIn('当前生图额度已达上限（HTTP 429）', result.stderr)
        self.assertNotIn('zenmux', result.stderr)

        dirty_cases = [
            ('OpenAI rejected prompt', 'OpenAI'),
            ('yir 上游报错', 'yir'),
            ('zenmux 渠道限流', 'zenmux'),
            ('上游报错', '上游'),
            ('模型服务限流', '模型服务'),
            ('供应商异常', '供应商'),
            ('渠道维护中', '渠道'),
            ('线路拥堵', '线路'),
            ('aigocode 限流', 'aigocode'),
            ('ZenMuxError 异常', 'ZenMuxError'),
            ('OpenAIError 失败', 'OpenAIError'),
            ('YirTimeout 超时', 'YirTimeout'),
            ('Error: boom\n    at handler (/app/index.js:12:3)', 'handler'),
        ]
        for status, expected_code in ((400, 2), (429, 7)):
            for dirty, marker in dirty_cases:
                with self.subTest(status=status, dirty=dirty):
                    self.status = status
                    self.raw = json.dumps({'error': {'message': dirty}})
                    result = self.call('image', '<说明>')
                    self.assertEqual(result.returncode, expected_code)
                    self.assertNotIn(marker, result.stderr)
                    self.assertNotIn('/app/index.js', result.stderr)
                    self.assertEqual(self.recovery_files(), [])
                    self.assertEqual(self.request_files(), [])

    def test_status_5xx_structured_and_unstructured_never_leak_or_leave_files(self):
        key = '00000000-0000-4000-8000-000000000000'
        cases = [
            (504, json.dumps({'request_id': 'req_0123abcd', 'error': {'code': 'timeout', 'message': '<upstream secret>'}})),
            (502, json.dumps({'request_id': 'req_0123abcd', 'error': {'code': 'upstream_error', 'message': 'ZenMuxError'}})),
            (503, json.dumps({'request_id': 'req_0123abcd', 'error': {'code': 'unavailable', 'message': 'aigocode down'}})),
            (503, '<html><provider detail></html>'),
        ]
        for extra_args in ((), ('--out', 'assets/recovered.png')):
            for status, raw in cases:
                with self.subTest(extra_args=extra_args, status=status):
                    self.status = status
                    self.raw = raw
                    result = self.call('status', key, *extra_args)
                    self.assertEqual(result.returncode, 7)
                    self.assertEqual(result.stdout, '')
                    self.assertIn(f'HTTP {status}', result.stderr)
                    self.assertIn('请稍后用同一命令重试', result.stderr)
                    self.assertIn('不要重新生图', result.stderr)
                    for forbidden in ('未扣费', 'upstream secret', 'ZenMuxError', 'aigocode', 'provider detail', '生成响应保留', '请求信息保留'):
                        self.assertNotIn(forbidden, result.stderr)
                    self.assertEqual(self.recovery_files(), [])
                    self.assertEqual(self.request_files(), [])

    def test_status_and_balance_429_use_command_specific_messages(self):
        key = '00000000-0000-4000-8000-000000000000'
        self.status = 429
        self.response_headers = {'Retry-After': '15'}
        self.raw = json.dumps({
            'request_id': 'req_abcdef12',
            'error': {'code': 'rate_limit_exceeded', 'message': 'aigocode ZenMuxError 429'},
        })

        for extra_args in ((), ('--out', 'assets/recovered.png')):
            with self.subTest(command='status', extra_args=extra_args):
                result = self.call('status', key, *extra_args)
                self.assertEqual(result.returncode, 7)
                self.assertEqual(result.stdout, '')
                self.assertEqual(
                    result.stderr.strip(),
                    'oiloil 查询请求过于频繁（HTTP 429）（建议 15s 后重试），请稍后用同一命令重试，不要重新生图。',
                )
                for forbidden in ('未扣费', 'aigocode', 'ZenMuxError', '请求信息保留'):
                    self.assertNotIn(forbidden, result.stderr)
                self.assertEqual(self.recovery_files(), [])
                self.assertEqual(self.request_files(), [])

        result = self.call('balance')
        self.assertEqual(result.returncode, 7)
        self.assertEqual(result.stdout, '')
        self.assertEqual(
            result.stderr.strip(),
            'oiloil 余额查询过于频繁（HTTP 429）（建议 15s 后重试），请稍后重试；任务照常继续。',
        )
        for forbidden in ('未扣费', 'aigocode', 'ZenMuxError'):
            self.assertNotIn(forbidden, result.stderr)

    def test_status_out_disconnect_leaves_no_request_file(self):
        key = '00000000-0000-4000-8000-000000000000'
        self.disconnect = True
        result = self.call('status', key, '--out', 'assets/lost.png')
        self.assertEqual(result.returncode, 6)
        self.assertEqual(result.stdout, '')
        self.assertEqual(
            result.stderr.strip(),
            '连接 oiloil 失败或请求超时，暂时无法查询原请求状态。请检查网络后用同一命令重试；不要重新生图。',
        )
        for forbidden in ('原请求幂等键', '请求信息保留在', '生成响应保留'):
            self.assertNotIn(forbidden, result.stderr)
        self.assertEqual(self.recovery_files(), [])
        self.assertEqual(self.request_files(), [])

    def test_invalid_balance_is_not_reported_as_success(self):
        for raw in ('{}', '{"balance":"93"}', '{"balance":-1}', 'null', '<invalid>'):
            self.raw = raw
            result = self.call('balance')
            self.assertEqual(result.returncode, 7)
            self.assertEqual(result.stdout, '')

    def test_preferences_path_for_xdg_default_and_windows(self):
        cases = [[{}, 'linux', '/test-user'],
                 [{'XDG_CONFIG_HOME': '/xdg'}, 'darwin', '/test-user'],
                 [{'APPDATA': 'C:\\roaming', 'XDG_CONFIG_HOME': 'C:\\ignored'}, 'win32', 'C:\\user'],
                 [{}, 'win32', 'C:\\user']]
        result = self.evaluate(f'console.log(JSON.stringify({json.dumps(cases)}.map(args => cli.preferencesPath(...args))));')
        self.assertEqual(result, ['/test-user/.config/oil/preferences.json',
                                  '/xdg/oil/preferences.json',
                                  'C:\\roaming\\oil\\preferences.json',
                                  'C:\\user\\AppData\\Roaming\\oil\\preferences.json'])

    def test_pref_roundtrip_clear_idempotent_and_offline(self):
        self.env.pop('OIL_TOKEN')
        self.env['OIL_IMAGE_API'] = 'invalid-not-used-by-pref'
        pref_file = self.cwd / 'config/oil/preferences.json'

        # Unset when file does not exist
        result = self.call('pref')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertIn('unset', result.stdout)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        self.assertFalse(pref_file.exists())

        # Clear when file does not exist is idempotent and does not create the file
        result = self.call('pref', 'clear')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertIn('unset', result.stdout)
        self.assertFalse(pref_file.exists())

        # Set oiloil
        result = self.call('pref', 'set', 'oiloil')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertIn('oiloil', result.stdout)
        self.assertTrue(pref_file.is_file())
        self.assertEqual(json.loads(pref_file.read_text(encoding='utf-8')), {'image_tool': 'oiloil'})
        if os.name == 'posix':
            self.assertEqual(pref_file.stat().st_mode & 0o777, 0o600)

        result = self.call('pref')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('oiloil', result.stdout)
        self.assertEqual(len(result.stdout.splitlines()), 1)

        # Switch to host
        result = self.call('pref', 'set', 'host')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('host', result.stdout)
        self.assertEqual(json.loads(pref_file.read_text(encoding='utf-8')), {'image_tool': 'host'})

        result = self.call('pref')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('host', result.stdout)

        # Clear removes empty preferences.json
        result = self.call('pref', 'clear')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('unset', result.stdout)
        self.assertFalse(pref_file.exists())

        # Back to unset
        result = self.call('pref')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('unset', result.stdout)

        # No temporary files left behind and zero network requests
        self.assertEqual(list((self.cwd / 'config/oil').glob('*.tmp')), [])
        self.assertEqual(self.requests, [])

    def test_pref_preserves_other_fields_and_recovers_from_corrupt_json(self):
        self.env.pop('OIL_TOKEN')
        pref_file = self.cwd / 'config/oil/preferences.json'
        pref_file.parent.mkdir(parents=True, exist_ok=True)
        pref_file.write_text(json.dumps({'theme': 'dark', 'nested': {'k': 1}}), encoding='utf-8')

        # Unset when image_tool is absent
        result = self.call('pref')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('unset', result.stdout)

        # Set preserves existing unrelated fields
        result = self.call('pref', 'set', 'oiloil')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(pref_file.read_text(encoding='utf-8')),
                         {'theme': 'dark', 'nested': {'k': 1}, 'image_tool': 'oiloil'})

        # Clear removes only image_tool and keeps remaining fields
        result = self.call('pref', 'clear')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(pref_file.is_file())
        self.assertEqual(json.loads(pref_file.read_text(encoding='utf-8')),
                         {'theme': 'dark', 'nested': {'k': 1}})

        # Corrupt or non-object JSON is safely treated as unset and recoverable
        for raw in ('{broken', 'null', '[]', '"text"', '{"image_tool":"other"}', '{"image_tool":42}'):
            with self.subTest(raw=raw):
                pref_file.write_text(raw, encoding='utf-8')
                result = self.call('pref')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('unset', result.stdout)

        pref_file.write_text('{broken', encoding='utf-8')
        result = self.call('pref', 'set', 'host')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(pref_file.read_text(encoding='utf-8')), {'image_tool': 'host'})

        pref_file.write_text('{broken', encoding='utf-8')
        result = self.call('pref', 'clear')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(pref_file.exists())
        self.assertEqual(self.requests, [])

    def test_pref_invalid_arguments_return_usage_error(self):
        self.env.pop('OIL_TOKEN')
        for args in (['pref', 'get'], ['pref', 'set'], ['pref', 'set', 'other'],
                     ['pref', 'set', 'OILOIL'], ['pref', 'set', 'oiloil', 'extra'],
                     ['pref', 'clear', 'extra'], ['pref', '--', 'out'],
                     ['pref', '--timeout=1000'], ['pref', '--out=assets/a.png']):
            with self.subTest(args=args):
                result = self.call(*args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn('--help', result.stderr)
        self.assertEqual(self.requests, [])

    def test_pref_directory_collision_fails_cleanly_without_tmp_files(self):
        self.env.pop('OIL_TOKEN')
        pref_dir = self.cwd / 'config/oil/preferences.json'
        pref_dir.mkdir(parents=True)
        for args in (('pref',), ('pref', 'set', 'oiloil'), ('pref', 'clear')):
            with self.subTest(args=args):
                result = self.call(*args)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn('本地操作失败', result.stderr)
        self.assertTrue(pref_dir.is_dir())
        self.assertEqual(list(pref_dir.parent.glob('*.tmp')), [])
        self.assertEqual(self.requests, [])

    def test_pref_atomic_rename_failure_preserves_original_and_cleans_tmp(self):
        self.env.pop('OIL_TOKEN')
        pref_file = self.cwd / 'config/oil/preferences.json'
        pref_file.parent.mkdir(parents=True, exist_ok=True)
        original = json.dumps({'image_tool': 'oiloil', 'theme': 'dark'}, indent=2) + '\n'
        pref_file.write_text(original, encoding='utf-8')

        shim = self.cwd / 'fail-pref-rename.mjs'
        shim.write_text('''import fs from 'node:fs/promises';
const realRename = fs.rename;
fs.rename = async (oldPath, newPath) => {
  if (String(newPath).endsWith('preferences.json')) {
    await fs.access(oldPath);
    if (!String(oldPath).includes('.preferences.')) throw new Error('unexpected tmp name');
    throw Object.assign(new Error('fixture rename failed'), { code: 'EIO' });
  }
  return realRename(oldPath, newPath);
};''', encoding='utf-8')

        result = self.call('pref', 'set', 'host', preload=shim)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertIn('本地操作失败', result.stderr)
        self.assertNotIn('fixture rename failed', result.stderr)
        self.assertEqual(pref_file.read_text(encoding='utf-8'), original)
        self.assertEqual(list(pref_file.parent.glob('*.tmp')), [])
        self.assertEqual(list(pref_file.parent.glob('.preferences.*.tmp')), [])
        self.assertEqual(self.requests, [])

    def test_pref_never_reads_or_modifies_config_json(self):
        self.env.pop('OIL_TOKEN')
        config = self.cwd / 'config/oil/config.json'
        config.parent.mkdir(parents=True, exist_ok=True)
        original = '{"token":"config-test-token","api":"https://example.invalid"}\n'
        config.write_text(original, encoding='utf-8')
        fixed_mtime = 1700000000_000000000
        os.utime(config, ns=(fixed_mtime, fixed_mtime))
        before = config.stat()

        locked = os.name == 'posix' and hasattr(os, 'geteuid') and os.geteuid() != 0
        if locked:
            config.chmod(0o000)
        try:
            for args in (('pref',), ('pref', 'set', 'oiloil'), ('pref',), ('pref', 'set', 'host'), ('pref', 'clear')):
                result = self.call(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
        finally:
            if locked:
                config.chmod(0o600)

        after = config.stat()
        self.assertEqual(config.read_text(encoding='utf-8'), original)
        self.assertEqual(after.st_mtime_ns, before.st_mtime_ns)
        self.assertEqual(after.st_ino, before.st_ino)
        self.assertEqual(self.requests, [])

    def test_preflight_merges_pref_login_and_balance(self):
        # 1) pref=oiloil + 已登录：单次命令合并返回偏好、登录态与余额
        self.assertEqual(self.call('pref', 'set', 'oiloil').returncode, 0)
        r1 = self.call('preflight', '--json')
        self.assertEqual(r1.returncode, 0, r1.stderr)
        data1 = json.loads(r1.stdout)
        self.assertEqual(data1, {'pref': 'oiloil', 'logged_in': True, 'balance': {'status': 'ok', 'balance': 93}})
        self.assertEqual(len([req for req in self.requests if req['path'] == '/v1/credits']), 1)

        # 2) pref=host 时默认跳过远端余额查询（0 次 /v1/credits 请求）
        self.requests.clear()
        self.assertEqual(self.call('pref', 'set', 'host').returncode, 0)
        r2 = self.call('preflight', '--json')
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(json.loads(r2.stdout), {'pref': 'host', 'logged_in': True, 'balance': {'status': 'skipped', 'reason': 'pref_host', 'balance': None}})
        self.assertEqual(self.requests, [])

        # 3) 未登录时直接返回 unauthenticated，不发起请求
        self.assertEqual(self.call('pref', 'clear').returncode, 0)
        no_tok = dict(self.env, OIL_TOKEN='', XDG_CONFIG_HOME=str(self.cwd / 'empty-cfg'), APPDATA=str(self.cwd / 'empty-cfg'))
        r3 = subprocess.run([NODE, str(SCRIPT), 'preflight', '--json'], cwd=self.cwd, env=no_tok, capture_output=True, text=True, timeout=15, encoding='utf-8')
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertEqual(json.loads(r3.stdout), {'pref': 'unset', 'logged_in': False, 'balance': {'status': 'unauthenticated', 'balance': None}})
        self.assertEqual(self.requests, [])

        # 4) 文本输出与参数校验
        self.assertEqual(self.call('pref', 'set', 'host').returncode, 0)
        r4 = self.call('preflight')
        self.assertEqual(r4.returncode, 0, r4.stderr)
        self.assertIn('生图偏好：host', r4.stdout)
        self.assertIn('已跳过', r4.stdout)
        self.assertEqual(self.call('balance', '--json').returncode, 2)
        self.assertEqual(self.call('preflight', 'extra').returncode, 2)


    def _write_png(self, name, width, height, rgba):
        import struct, zlib
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        raw = b''.join(b'\x00' + bytes(rgba) * width for _ in range(height))
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(raw, 0)) + chunk(b'IEND', b''))
        # pad with a tEXt chunk so the file exceeds 2 MiB while remaining a valid PNG
        pad = b'x' * (2 * 1024 * 1024)
        png = png[:-12] + chunk(b'tEXt', b'pad\x00' + pad) + png[-12:]
        f = self.cwd / name; f.write_bytes(png); return f

    def test_reference_over_limit_auto_transcodes_and_alpha_to_webp(self):
        # opaque >2MiB -> JPEG <=2MiB
        f = self._write_png('big-opaque.png', 64, 64, (200, 40, 40, 255))
        self.assertGreater(f.stat().st_size, 2 * 1024 * 1024)
        result = self.call('image', '<改>', '--ref', str(f))
        self.assertEqual(result.returncode, 0, result.stderr)
        ref = self.requests[-1]['body']['reference_image']
        self.assertTrue(ref.startswith('data:image/jpeg;base64,'), ref[:40])
        self.assertLessEqual(len(base64.b64decode(ref.split(',',1)[1])), 2 * 1024 * 1024)
        # alpha >2MiB -> WebP
        self.requests.clear()
        f2 = self._write_png('big-alpha.png', 64, 64, (40, 200, 40, 128))
        result = self.call('image', '<改>', '--ref', str(f2))
        self.assertEqual(result.returncode, 0, result.stderr)
        ref2 = self.requests[-1]['body']['reference_image']
        self.assertTrue(ref2.startswith('data:image/webp;base64,'), ref2[:40])
        self.assertLessEqual(len(base64.b64decode(ref2.split(',',1)[1])), 2 * 1024 * 1024)

    def test_preflight_host_image_route_matrix(self):
        cases = [
            ('oiloil', True, 93, 'yes', 'oiloil'),
            ('oiloil', True, 2, 'yes', 'host'),
            ('oiloil', True, 2, 'no', 'prompt-only'),
            ('oiloil', False, None, 'yes', 'host'),
            ('oiloil', False, None, 'no', 'prompt-only'),
            ('host', True, 93, 'yes', 'host'),
            ('host', True, 93, 'no', 'ask'),
            ('host', True, 1, 'no', 'prompt-only'),
            ('host', False, None, 'yes', 'host'),
            ('host', False, None, 'no', 'prompt-only'),
            ('unset', True, 93, 'yes', 'ask'),
            ('unset', True, 93, 'no', 'ask'),
            ('unset', False, None, 'yes', 'host'),
            ('unset', False, None, 'no', 'prompt-only'),
            ('unset', True, 1, 'yes', 'host'),
            ('unset', True, 1, 'no', 'prompt-only'),
        ]
        for pref, logged, bal, host, expected in cases:
            with self.subTest(pref=pref, logged=logged, bal=bal, host=host):
                self.call('pref', 'clear')
                if pref != 'unset': self.assertEqual(self.call('pref', 'set', pref).returncode, 0)
                env = dict(self.env)
                if not logged: env['OIL_TOKEN'] = ''
                self.credits_balance = 93 if bal is None else bal
                r = subprocess.run([NODE, str(SCRIPT), 'preflight', '--host-image', host, '--json'], cwd=self.cwd, env=env, capture_output=True, text=True, timeout=15, encoding='utf-8')
                self.assertEqual(r.returncode, 0, r.stderr)
                data = json.loads(r.stdout)
                self.assertEqual(data['pref'], pref)
                self.assertEqual(data.get('route'), expected, data)
                self.assertIn('notice', data)
                if pref == 'host' and host == 'no' and expected == 'ask':
                    self.assertIn('未确认前不要生成', data['notice'])
                self.credits_balance = 93
        self.call('pref', 'set', 'oiloil')
        r = self.call('preflight', '--host-image', 'yes')
        self.assertIn('生图路由：oiloil', r.stdout)
        self.assertEqual(self.call('preflight', '--host-image', 'maybe', '--json').returncode, 2)
        self.assertEqual(self.call('balance', '--host-image', 'yes').returncode, 2)

    def test_compute_route_full_matrix_via_node_import(self):
        script = "import {computeRoute} from './scripts/oiloil-image.mjs'; const B=(b)=>({status:'ok',balance:b}); const cases=[['oiloil',true,B(93),'yes','oiloil'],['oiloil',true,B(93),'no','oiloil'],['oiloil',true,B(3),'yes','oiloil'],['oiloil',true,B(2),'yes','host'],['oiloil',true,B(2),'no','prompt-only'],['oiloil',false,null,'yes','host'],['oiloil',false,null,'no','prompt-only'],['host',true,B(93),'yes','host'],['host',true,B(93),'no','ask'],['host',true,B(1),'no','prompt-only'],['host',false,null,'yes','host'],['host',false,null,'no','prompt-only'],['unset',true,B(93),'yes','ask'],['unset',true,B(93),'no','ask'],['unset',false,null,'yes','host'],['unset',false,null,'no','prompt-only'],['unset',true,B(1),'yes','host'],['unset',true,B(1),'no','prompt-only']]; let bad=[]; for(const [p,li,b,h,exp] of cases){const got=computeRoute(p,{loggedIn:li,balance:b,hostImage:h}); if(got.route!==exp) bad.push([p,li,b,h,exp,got]); if(exp==='ask'&&li&&b&&h==='yes'&&!/pref set/.test(got.notice)) bad.push(['notice',p,got.notice]); if(exp==='host'&&p==='oiloil'&&!got.notice) bad.push(['notice-host-fallback',p]); if(p==='host'&&exp==='ask'&&!/未确认前不要生成/.test(got.notice)) bad.push(['host-ask-notice',got.notice]);} console.log(JSON.stringify(bad)); process.exit(bad.length?1:0);"
        r = subprocess.run([NODE, '--input-type=module', '-e', script], cwd=ROOT, capture_output=True, text=True, timeout=15, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(json.loads(r.stdout), [])

    def test_reference_tall_image_scales_by_long_edge(self):
        # 600x2400 tall noisy PNG >2MiB: long-edge 1536 => width 384, height 1536 must really happen when needed.
        # Use random-ish incompressible pixels via zlib level 0 rows.
        import struct, zlib, random
        rnd = random.Random(42)
        width, height = 600, 2400
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        raw = b''.join(b'\x00' + bytes(rnd.randrange(256) for _ in range(width*4)) for _ in range(height))
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(raw, 0)) + chunk(b'IEND', b''))
        f = self.cwd / 'tall.png'; f.write_bytes(png)
        result = self.call('image', '<改>', '--ref', str(f))
        self.assertEqual(result.returncode, 0, result.stderr)
        ref = self.requests[-1]['body']['reference_image']
        out = base64.b64decode(ref.split(',',1)[1])
        self.assertLessEqual(len(out), 2*1024*1024)
        # decode dims cheaply: JPEG SOF or WebP header via node? Use PNG dimension check only if png; for jpeg parse SOF
        parsed=None
        if out[:4]==b'RIFF' and out[8:12]==b'WEBP':
            # VP8X: 24-bit w-1/h-1 LE at 24/27; VP8 lossy: after frame tag, 14bit dims at 26..
            if out[12:16]==b'VP8X':
                parsed=(int.from_bytes(out[24:27],'little')+1, int.from_bytes(out[27:30],'little')+1)
            elif out[12:16]==b'VP8 ':
                parsed=((out[26] | (out[27]<<8)) & 0x3fff, (out[28] | (out[29]<<8)) & 0x3fff)
        if out[:2]==b'\xff\xd8':
            i=2
            while i < len(out)-9:
                if out[i]!=0xff: i+=1; continue
                m=out[i+1]
                if m in (0xc0,0xc1,0xc2): parsed=(struct.unpack('>H',out[i+7:i+9])[0], struct.unpack('>H',out[i+5:i+7])[0]); break
                i+=2+struct.unpack('>H',out[i+2:i+4])[0]
        self.assertIsNotNone(parsed, ref[:60])
        self.assertLessEqual(max(parsed), 1536, parsed)
        self.assertLess(parsed[0], width, f"width must shrink for tall image, got {parsed}")

    def test_reference_transcode_failure_reports_reason_not_read_error(self):
        import struct, zlib
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 8000, 6000, 8, 6, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(b'\x00' + b'x'*100)) + chunk(b'tEXt', b'p\x00' + b'x'*(2*1024*1024)) + chunk(b'IEND', b''))
        f = self.cwd / 'broken-big.png'; f.write_bytes(png)
        env = dict(self.env, CHROME_PATH=str(self.cwd / 'no-such-chrome'))
        result = subprocess.run([NODE, str(SCRIPT), 'image', '<改>', '--ref', str(f)], cwd=self.cwd, env=env, capture_output=True, text=True, timeout=30, encoding='utf-8')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('自动转码失败', result.stderr, result.stderr)
        self.assertNotIn('无法读取参考图', result.stderr)
        self.assertEqual(self.requests, [])

    def test_reference_oversize_after_transcode_exits_2(self):
        # 以同样本直接验证 prep 限字节分支的 oversize 返回，再用真实 CLI（小阈值副本）验证退出码 2
        import struct, zlib, random, shutil
        rnd = random.Random(7)
        width, height = 800, 800
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        raw = b''.join(bytes([0]) + bytes(rnd.randrange(256) for _ in range(width*4)) for _ in range(height))
        png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(raw, 0)) + chunk(b'IEND', b''))
        f = self.cwd / 'oversize.png'; f.write_bytes(png)
        self.assertGreater(f.stat().st_size, 64 * 1024)
        # 副本中把 MAX_REF 缩小到 64KiB：任何真实图片在 1024 档都不可能压到该阈值下，稳定触发 oversize 分支
        stubdir = self.cwd / 'stub-skill'; stubdir.mkdir()
        src = SCRIPT.read_text(encoding='utf-8')
        self.assertIn('const MAX_REF = 2 * 1024 * 1024;', src)
        (stubdir / 'oiloil-image.mjs').write_text(src.replace('const MAX_REF = 2 * 1024 * 1024;', 'const MAX_REF = 64 * 1024;'), encoding='utf-8')
        shutil.copy(ROOT / 'scripts' / 'prep-image.mjs', stubdir / 'prep-image.mjs')
        shutil.copy(ROOT / 'scripts' / 'chrome.mjs', stubdir / 'chrome.mjs')
        result = self.call('image', '<改>', '--ref', str(f), script=stubdir / 'oiloil-image.mjs')
        self.assertEqual(result.returncode, 2, result.stderr + result.stdout)
        self.assertIn('自动转码后仍超限', result.stderr)
        self.assertEqual(self.requests, [])

if __name__ == '__main__':
    unittest.main()
