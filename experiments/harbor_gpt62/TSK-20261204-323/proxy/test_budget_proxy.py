"""Offline contract tests: only ephemeral loopback HTTP servers are used."""
import contextlib
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import select
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest

ROOT = Path(__file__).resolve().parent
PROGRAM = ROOT / 'budget_proxy.py'
TOKEN = 'offline-client-token-32-characters-minimum'


class FixtureHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers['Content-Length']))
        self.server.requests.append((self.path, dict(self.headers), json.loads(raw)))
        mode = self.server.mode
        if mode == 'redirect':
            self.send_response(307)
            self.send_header('Location', f'http://127.0.0.1:{self.server.server_port}/redirected')
            self.end_headers()
            return
        if mode == 'slow':
            time.sleep(1)
            return
        model = 'wrong-model' if mode in ('wrong_model', 'wrong_model_slow') else 'gpt-6.2-sol'
        response = {'id': 'resp_offline', 'object': 'response', 'model': model,
                    'status': 'completed', 'usage': {'input_tokens': self.server.tokens - 10,
                    'output_tokens': 10, 'total_tokens': self.server.tokens}}
        event = 'response.failed' if mode == 'failed' else 'response.completed'
        payload = {'type': event, 'response': response}
        if mode == 'failed':
            payload['response']['error'] = {'code': 'fixture_error', 'message': 'not logged'}
        wire = (b'event: response.created\ndata: {"type":"response.created"}\n\n' +
                ('event: ' + event + '\ndata: ' + json.dumps(payload) + '\n\n').encode() +
                b'data: [DONE]\n\n')
        self.server.last_wire = wire
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('x-request-id', 'fixture-request')
        self.end_headers()
        for part in (wire[:17], wire[17:79], wire[79:]):
            self.wfile.write(part)
            self.wfile.flush()
        if mode == 'wrong_model_slow':
            time.sleep(1)


class BudgetProxyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='.offline-test-', dir=ROOT)
        self.folder = Path(self.tmp.name)
        self.ledger = self.folder / 'ledger.sqlite3'
        self.tokenfile = self.folder / 'token'
        self.tokenfile.write_text(TOKEN)
        self.tokenfile.chmod(0o600)
        self.upstream = ThreadingHTTPServer(('127.0.0.1', 0), FixtureHandler)
        self.upstream.requests, self.upstream.mode, self.upstream.tokens = [], 'ok', 100
        self.thread = threading.Thread(target=self.upstream.serve_forever, daemon=True)
        self.thread.start()
        self.processes = []

    def tearDown(self):
        for process in self.processes:
            if process.poll() is None:
                process.terminate()
            with contextlib.suppress(subprocess.TimeoutExpired):
                process.communicate(timeout=3)
            if process.poll() is None:
                process.kill()
                process.communicate()
        self.upstream.shutdown()
        self.upstream.server_close()
        self.thread.join()
        self.tmp.cleanup()

    def start(self, trial='trial-one', deadline=3):
        args = [sys.executable, str(PROGRAM), '--offline-upstream',
                f'http://127.0.0.1:{self.upstream.server_port}/v1/responses',
                '--token-file', str(self.tokenfile), '--ledger', str(self.ledger),
                '--trial-id', trial, '--bind', '127.0.0.1', '--port', '0',
                '--deadline-seconds', str(deadline), '--lifetime-seconds', '30']
        process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.processes.append(process)
        readable, _, _ = select.select([process.stdout], [], [], 4)
        line = process.stdout.readline() if readable else ''
        error = process.stderr.read() if process.poll() is not None else 'no readiness output'
        self.assertTrue(line, f'Proxy did not start: {error}')
        ready = json.loads(line)
        self.assertEqual(ready['event'], 'ready')
        return process, ready['port']

    def stop(self, process):
        process.terminate()
        process.communicate(timeout=3)

    def request(self, port, ordinal=0, model='gpt-6.2-sol', token=TOKEN,
                path='/v1/responses', extra=None):
        body = {'model': model, 'input': f'fixture {ordinal}', 'stream': True,
                'max_output_tokens': 999999, 'reasoning': {'effort': 'high'}}
        if extra:
            body.update(extra)
        conn = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
        conn.request('POST', path, json.dumps(body), {'Authorization': 'Bearer ' + token,
                                                    'Content-Type': 'application/json'})
        response = conn.getresponse()
        result = response.status, response.read()
        conn.close()
        return result

    def status(self):
        result = subprocess.run([sys.executable, str(PROGRAM), '--status', '--ledger', str(self.ledger)],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_stream_passthrough_enforces_bounds_and_does_not_persist_image(self):
        # Catches unchecked output/effort, altered SSE, missing usage, or raw-payload logging.
        _, port = self.start()
        marker = 'UNIQUE_RAW_IMAGE_PAYLOAD_MUST_NEVER_PERSIST'
        status, body = self.request(port, model='openai/gpt-6.2-sol', extra={
            'input': [{'role': 'user', 'content': [{'type': 'input_image',
                       'image_url': 'data:image/jpeg;base64,' + marker}]}]})
        self.assertEqual(status, 200)
        self.assertEqual(body, self.upstream.last_wire)
        sent = self.upstream.requests[0]
        self.assertEqual(sent[0], '/v1/responses')
        self.assertEqual(sent[2]['model'], 'gpt-6.2-sol')
        self.assertEqual(sent[2]['max_output_tokens'], 2048)
        self.assertEqual(sent[2]['reasoning']['effort'], 'low')
        self.assertNotEqual(sent[1]['Authorization'], 'Bearer ' + TOKEN)
        snapshot = self.status()
        self.assertEqual(snapshot['forwarded_count'], 1)
        self.assertEqual(snapshot['received_total_tokens'], 100)
        self.assertEqual(snapshot['attempts'][0]['model_returned'], 'gpt-6.2-sol')
        self.assertIsNone(snapshot['attempts'][0]['cost_amount'])
        self.assertEqual(snapshot['attempts'][0]['state'], 'completed')
        for path in self.folder.iterdir():
            if path != self.tokenfile and path.is_file():
                raw = path.read_bytes()
                self.assertNotIn(marker.encode(), raw)
                self.assertNotIn(TOKEN.encode(), raw)

    def test_wrong_auth_path_and_model_never_dispatch(self):
        # Catches route, token, and model bypass before reservation.
        _, port = self.start()
        for kwargs in ({'token': 'wrong'}, {'path': '/v1/responses/compact'},
                       {'path': '/v1/chat/completions'}, {'model': 'gpt-5.4-mini'}):
            self.assertEqual(self.request(port, **kwargs)[0], 400)
        self.assertEqual(len(self.upstream.requests), 0)
        status = self.status()
        self.assertEqual(status['forwarded_count'], 0)
        self.assertEqual(len(status['errors']), 4)

    def test_per_trial_and_total_caps_survive_restart(self):
        # Catches reset-on-restart and checking total after dispatch.
        process, port = self.start()
        for i in range(4):
            self.assertEqual(self.request(port, i)[0], 200)
        self.assertEqual(self.request(port, 4)[0], 400)
        self.stop(process)
        process, port = self.start()
        self.assertEqual(self.request(port, 5)[0], 400)
        self.stop(process)
        process, port = self.start('trial-two')
        for i in range(4):
            self.assertEqual(self.request(port, i)[0], 200)
        self.stop(process)
        _, port = self.start('trial-three')
        self.assertEqual(self.request(port, 10)[0], 400)
        self.assertEqual(len(self.upstream.requests), 8)
        self.assertEqual(self.status()['forwarded_count'], 8)

    def test_duplicate_request_across_processes_is_not_redispatched(self):
        # Catches retry of an already reserved request with a shared ledger.
        _, port1 = self.start()
        _, port2 = self.start()
        self.assertEqual(self.request(port1, 42)[0], 200)
        self.assertEqual(self.request(port2, 42)[0], 400)
        self.assertEqual(len(self.upstream.requests), 1)
        self.assertEqual(self.status()['forwarded_count'], 1)

    def test_redirect_is_not_followed_and_remains_charged(self):
        # Catches automatic urllib redirects and releasing failed reservations.
        self.upstream.mode = 'redirect'
        _, port = self.start()
        self.assertEqual(self.request(port)[0], 502)
        self.assertEqual(len(self.upstream.requests), 1)
        record = self.status()['attempts'][0]
        self.assertEqual(record['http_status'], 307)
        self.assertEqual(record['state'], 'upstream_http_error')
        self.assertIsNone(record['usage'])

    def test_token_receipt_threshold_latches_closed(self):
        # Catches allowing another dispatch after a large usage receipt.
        self.upstream.tokens = 30000
        _, port = self.start()
        self.assertEqual(self.request(port)[0], 200)
        self.assertEqual(self.request(port, 1)[0], 400)
        self.assertEqual(len(self.upstream.requests), 1)
        self.assertEqual(self.status()['received_total_tokens'], 30000)

    def test_response_model_mismatch_latches_closed(self):
        # Catches silently accepting a provider-side model fallback.
        self.upstream.mode = 'wrong_model'
        _, port = self.start()
        self.assertEqual(self.request(port)[0], 200)
        self.assertEqual(self.request(port, 1)[0], 400)
        self.assertEqual(self.status()['attempts'][0]['state'], 'model_mismatch')
        self.assertEqual(self.status()['attempts'][0]['model_returned'], 'wrong-model')

    def test_model_mismatch_halt_survives_later_stream_timeout(self):
        # Catches a terminal mismatch receipt being erased by a later transport error.
        self.upstream.mode = 'wrong_model_slow'
        _, port = self.start(deadline=0.2)
        self.assertEqual(self.request(port)[0], 200)
        self.assertEqual(self.request(port, 1)[0], 400)
        self.assertEqual(len(self.upstream.requests), 1)

    def test_unknown_method_is_rejected_and_audited(self):
        # Catches the BaseHTTPRequestHandler default bypassing the error ledger.
        _, port = self.start()
        conn = http.client.HTTPConnection('127.0.0.1', port, timeout=3)
        conn.request('TRACE', '/v1/responses')
        response = conn.getresponse()
        response.read()
        self.assertEqual(response.status, 400)
        conn.close()
        self.assertEqual(len(self.status()['errors']), 1)
        self.assertEqual(len(self.upstream.requests), 0)

    def test_wall_clock_deadline_keeps_unknown_dispatch_counted(self):
        # Catches unbounded streaming/connect waits and deleting ambiguous attempts.
        self.upstream.mode = 'slow'
        _, port = self.start(deadline=0.2)
        start = time.monotonic()
        self.assertEqual(self.request(port)[0], 504)
        self.assertLess(time.monotonic() - start, 0.9)
        record = self.status()['attempts'][0]
        self.assertEqual(record['state'], 'deadline')
        self.assertIsNone(record['usage'])
        self.assertTrue(record['billing_ambiguous'])
        self.assertEqual(self.status()['forwarded_count'], 1)

    def test_interrupted_reservation_survives_process_death(self):
        # Catches relying on a completion write to account for a dispatched request.
        self.upstream.mode = 'slow'
        process, port = self.start()
        result = []
        def launch():
            try:
                result.append(self.request(port, 99))
            except (OSError, http.client.HTTPException):
                pass
        worker = threading.Thread(target=launch)
        worker.start()
        deadline = time.monotonic() + 2
        while not self.upstream.requests and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertEqual(len(self.upstream.requests), 1)
        process.kill()
        process.communicate()
        worker.join(timeout=2)
        self.assertEqual(self.status()['forwarded_count'], 1)
        self.upstream.mode = 'ok'
        _, port = self.start()
        self.assertEqual(self.request(port, 99)[0], 400)
        self.assertEqual(len(self.upstream.requests), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
