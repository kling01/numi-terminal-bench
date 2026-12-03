#!/usr/bin/env python3
"""Task 323 bounded Responses proxy. Live credentials are loaded only with --live."""
from __future__ import annotations

import argparse
import contextlib
from datetime import datetime, timezone
import hashlib
import hmac
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import socket
import sqlite3
import stat
import sys
import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
ENDPOINT = 'https://codex.sidereus-ai.com/v1/responses'
MODEL = 'gpt-6.2-sol'
POLICY = {'task_id': 'TSK-20261204-323', 'model': MODEL, 'endpoint': ENDPOINT,
          'max_per_trial': 4, 'max_total': 8, 'max_output_tokens': 2048,
          'reasoning_effort': 'low', 'received_token_stop': 30000,
          'retries': 0, 'fallback': False, 'schema_version': 1}
MAX_BODY = 16 * 1024 * 1024
MAX_RESPONSE = 8 * 1024 * 1024
MAX_EVENT = 2 * 1024 * 1024


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode()


class Rejected(Exception):
    pass


class Deadline(TimeoutError):
    pass


class Ledger:
    """Reservations commit with synchronous=FULL before any upstream operation."""
    def __init__(self, path, create=True, mode='offline'):
        self.path = Path(path).resolve()
        if not self.path.is_relative_to(ROOT):
            raise ValueError('ledger_outside_task_proxy_directory')
        if create:
            self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        elif not self.path.is_file():
            raise ValueError('ledger_missing')
        if self.path.exists() and not self.path.is_file():
            raise ValueError('ledger_not_regular')
        if create:
            with self.db() as db:
                db.executescript('''
                CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS attempts (
                  id INTEGER PRIMARY KEY, trial_id TEXT NOT NULL,
                  request_sha256 TEXT NOT NULL, raw_sha256 TEXT NOT NULL,
                  raw_bytes INTEGER NOT NULL, forwarded_bytes INTEGER NOT NULL,
                  reserved_at TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'reserved',
                  http_status INTEGER, model_returned TEXT, usage TEXT,
                  total_tokens INTEGER, error_code TEXT, finished_at TEXT,
                  response_sha256 TEXT, response_bytes INTEGER NOT NULL DEFAULT 0,
                  elapsed_seconds REAL, cost_amount REAL DEFAULT NULL,
                  billing_ambiguous INTEGER NOT NULL DEFAULT 1,
                  UNIQUE(trial_id, request_sha256));
                CREATE TABLE IF NOT EXISTS errors (
                  id INTEGER PRIMARY KEY, at TEXT NOT NULL, trial_id TEXT NOT NULL,
                  code TEXT NOT NULL, path_sha256 TEXT, attempt_id INTEGER);
                ''')
                db.execute('BEGIN IMMEDIATE')
                expected = canonical({'policy': POLICY, 'mode': mode}).decode()
                existing = db.execute("SELECT value FROM meta WHERE key='identity'").fetchone()
                if existing and existing[0] != expected:
                    raise ValueError('ledger_policy_or_mode_mismatch')
                db.execute("INSERT OR IGNORE INTO meta VALUES ('identity', ?)", (expected,))
                db.commit()
            self.path.chmod(0o600)

    @contextlib.contextmanager
    def db(self):
        db = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA synchronous=FULL')
        try:
            yield db
        finally:
            db.close()

    def error(self, trial, code, path='', attempt=None):
        with self.db() as db:
            db.execute('INSERT INTO errors(at,trial_id,code,path_sha256,attempt_id) VALUES (?,?,?,?,?)',
                       (now(), trial, code, digest(path.encode('utf-8', 'replace')), attempt))

    def reserve(self, trial, raw, forwarded):
        request_hash = digest(forwarded)
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            total, tokens = db.execute('SELECT COUNT(*),COALESCE(SUM(total_tokens),0) FROM attempts').fetchone()
            trial_count = db.execute('SELECT COUNT(*) FROM attempts WHERE trial_id=?', (trial,)).fetchone()[0]
            if db.execute("SELECT 1 FROM meta WHERE key='model_mismatch_halt'").fetchone():
                raise Rejected('model_mismatch_halt')
            if tokens >= POLICY['received_token_stop']:
                raise Rejected('received_token_limit')
            if total >= POLICY['max_total']:
                raise Rejected('total_call_limit')
            if trial_count >= POLICY['max_per_trial']:
                raise Rejected('trial_call_limit')
            if db.execute('SELECT 1 FROM attempts WHERE trial_id=? AND request_sha256=?',
                          (trial, request_hash)).fetchone():
                raise Rejected('duplicate_reserved_request')
            cursor = db.execute('''INSERT INTO attempts(trial_id,request_sha256,raw_sha256,
                       raw_bytes,forwarded_bytes,reserved_at) VALUES (?,?,?,?,?,?)''',
                       (trial, request_hash, digest(raw), len(raw), len(forwarded), now()))
            db.commit()
            return cursor.lastrowid

    def receipt(self, attempt, state, model, usage):
        # Record a terminal receipt immediately, before sending it to the client.
        total = usage.get('total_tokens') if usage is not None else None
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            if state == 'model_mismatch':
                db.execute("INSERT OR IGNORE INTO meta VALUES ('model_mismatch_halt', 'true')")
            db.execute('''UPDATE attempts SET state=?,model_returned=?,usage=?,total_tokens=?,
                       billing_ambiguous=? WHERE id=?''',
                       (state, model, json.dumps(usage) if usage is not None else None,
                        total, int(total is None), attempt))
            db.commit()

    def finish(self, attempt, state, status, error, response_hash, response_bytes, elapsed):
        with self.db() as db:
            db.execute('''UPDATE attempts SET state=?,http_status=?,error_code=?,finished_at=?,
                       response_sha256=?,response_bytes=?,elapsed_seconds=? WHERE id=?''',
                       (state, status, error, now(), response_hash, response_bytes, round(elapsed, 3), attempt))

    def snapshot(self):
        with self.db() as db:
            attempts = [dict(row) for row in db.execute('SELECT * FROM attempts ORDER BY id')]
            errors = [dict(row) for row in db.execute('SELECT * FROM errors ORDER BY id')]
            identity = json.loads(db.execute("SELECT value FROM meta WHERE key='identity'").fetchone()[0])
        for row in attempts:
            row['usage'] = json.loads(row['usage']) if row['usage'] else None
            row['billing_ambiguous'] = bool(row['billing_ambiguous'])
        return {**identity, 'forwarded_count': len(attempts),
                'received_total_tokens': sum(row['total_tokens'] or 0 for row in attempts),
                'unknown_usage_attempts': sum(row['total_tokens'] is None for row in attempts),
                'cost': {'amount': None, 'currency': None, 'status': 'unknown'},
                'attempts': attempts, 'errors': errors}


def safe_usage(raw):
    if not isinstance(raw, dict):
        return None
    usage = {key: raw[key] for key in ('input_tokens', 'output_tokens', 'total_tokens')
             if type(raw.get(key)) is int and 0 <= raw[key] <= 10**9}
    for key, subkey in (('input_tokens_details', 'cached_tokens'),
                        ('output_tokens_details', 'reasoning_tokens')):
        details = raw.get(key)
        if isinstance(details, dict) and type(details.get(subkey)) is int and 0 <= details[subkey] <= 10**9:
            usage[key] = {subkey: details[subkey]}
    if 'total_tokens' not in usage and 'input_tokens' in usage and 'output_tokens' in usage:
        usage['total_tokens'] = usage['input_tokens'] + usage['output_tokens']
    return usage or None


class SSEReceipt:
    def __init__(self, ledger, trial, attempt, secrets):
        self.ledger, self.trial, self.attempt = ledger, trial, attempt
        self.secrets = secrets
        self.buffer = b''
        self.state = 'incomplete_stream'
        self.error_code = None
        self.terminal = False

    def feed(self, chunk):
        self.buffer += chunk
        while True:
            match = re.search(br'\r?\n\r?\n', self.buffer)
            if not match:
                if len(self.buffer) > MAX_EVENT:
                    raise Rejected('sse_event_too_large')
                return
            event, self.buffer = self.buffer[:match.start()], self.buffer[match.end():]
            data = b'\n'.join(line[5:].lstrip(b' ') for line in event.splitlines() if line.startswith(b'data:'))
            if not data or data == b'[DONE]':
                continue
            try:
                payload = json.loads(data)
            except (ValueError, UnicodeError):
                raise Rejected('invalid_sse_json') from None
            if not isinstance(payload, dict):
                raise Rejected('invalid_sse_event')
            kind = payload.get('type')
            if kind not in ('response.completed', 'response.failed', 'response.incomplete', 'error'):
                continue
            if self.terminal:
                raise Rejected('duplicate_terminal_event')
            self.terminal = True
            response = payload.get('response')
            response = response if isinstance(response, dict) else {}
            returned = response.get('model')
            model = returned if isinstance(returned, str) and re.fullmatch(r'[A-Za-z0-9_./-]{1,128}', returned) else None
            if model is not None:
                for secret in self.secrets:
                    if secret:
                        model = model.replace(secret, '[REDACTED]')
            usage = safe_usage(response.get('usage'))
            self.state = 'completed' if kind == 'response.completed' else 'provider_error'
            if kind == 'response.completed' and returned != MODEL:
                self.state = 'model_mismatch'
            if self.state != 'completed':
                self.error_code = self.state
                self.ledger.error(self.trial, self.state, attempt=self.attempt)
            self.ledger.receipt(self.attempt, self.state, model, usage)


def strict_json(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            if key in value:
                raise ValueError('duplicate_key')
            value[key] = item
        return value
    def constant(value):
        raise ValueError('nonfinite_number')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


class ProxyHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'NumisBoundedResponses/1'

    def log_message(self, *args):
        pass  # Never print request paths, headers, provider errors, or bodies.

    def handle(self):
        seconds = min(self.server.deadline_seconds, self.server.expires - time.monotonic())
        if seconds <= 0:
            return
        self.connection.settimeout(seconds + 1)
        signal.setitimer(signal.ITIMER_REAL, seconds)
        try:
            super().handle()
        except (Deadline, TimeoutError, socket.timeout):
            self.server.ledger.error(self.server.trial_id, 'request_header_deadline')
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)

    def reply(self, code, name):
        self.close_connection = True
        raw = canonical({'error': {'type': 'bounded_proxy_error', 'code': name}})
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(raw)
        self.wfile.flush()

    def reject(self, code):
        self.server.ledger.error(self.server.trial_id, code, getattr(self, 'path', ''))
        self.reply(400, code)

    def send_error(self, code, message=None, explain=None):
        self.reject('http_parse_or_method_error')

    def do_GET(self):
        self.reject('method_not_allowed')

    do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_HEAD = do_GET

    def do_POST(self):
        self.close_connection = True
        ledger, trial = self.server.ledger, self.server.trial_id
        try:
            if self.path != '/v1/responses':
                raise Rejected('path_not_allowed')
            auth = self.headers.get_all('Authorization', [])
            if len(auth) != 1 or not hmac.compare_digest(auth[0].encode(), ('Bearer ' + self.server.token).encode()):
                raise Rejected('invalid_proxy_token')
            if self.headers.get('Transfer-Encoding') or self.headers.get('Upgrade'):
                raise Rejected('unsupported_transport')
            if self.headers.get('Content-Encoding', 'identity').lower() != 'identity':
                raise Rejected('unsupported_content_encoding')
            if self.headers.get_content_type() != 'application/json':
                raise Rejected('content_type_not_json')
            lengths = self.headers.get_all('Content-Length', [])
            if len(lengths) != 1 or not lengths[0].isdigit():
                raise Rejected('invalid_content_length')
            length = int(lengths[0])
            if not 0 < length <= MAX_BODY:
                raise Rejected('request_body_limit')
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise Rejected('truncated_request')
            try:
                payload = strict_json(raw)
            except (ValueError, UnicodeError):
                raise Rejected('invalid_json') from None
            if not isinstance(payload, dict) or payload.get('model') not in (MODEL, 'openai/' + MODEL):
                raise Rejected('model_not_allowed')
            reasoning = payload.get('reasoning', {})
            if not isinstance(reasoning, dict):
                raise Rejected('invalid_reasoning')
            payload.update(model=MODEL, max_output_tokens=2048, stream=True, store=False)
            payload['reasoning'] = {**reasoning, 'effort': 'low'}
            try:
                forwarded = canonical(payload)
            except (ValueError, TypeError):
                raise Rejected('invalid_json_value') from None
            attempt = ledger.reserve(trial, raw, forwarded)
        except Rejected as exc:
            self.reject(str(exc))
            return
        except (Deadline, TimeoutError, socket.timeout):
            ledger.error(trial, 'request_body_deadline', self.path)
            self.reply(504, 'request_body_deadline')
            return
        self.forward(attempt, forwarded)

    def forward(self, attempt, forwarded):
        ledger, trial = self.server.ledger, self.server.trial_id
        started = time.monotonic()
        hasher, byte_count, status = hashlib.sha256(), 0, None
        parser = SSEReceipt(ledger, trial, attempt, (self.server.token, self.server.upstream_key))
        state, error, sent_headers, connection = 'transport_error', None, False, None
        try:
            endpoint = urlsplit(self.server.upstream)
            factory = http.client.HTTPSConnection if endpoint.scheme == 'https' else http.client.HTTPConnection
            connection = factory(endpoint.hostname, endpoint.port, timeout=self.server.deadline_seconds + 1)
            headers = {'Authorization': 'Bearer ' + self.server.upstream_key,
                       'Content-Type': 'application/json', 'Accept': 'text/event-stream',
                       'Accept-Encoding': 'identity', 'User-Agent': 'NumisBoundedResponses/1'}
            for key, value in self.headers.items():
                if key.lower() in ('originator', 'openai-beta') or key.lower().startswith('x-codex-'):
                    headers[key] = value
            # http.client sends one request, does not follow redirects, and has no retry layer.
            connection.request('POST', endpoint.path, body=forwarded, headers=headers)
            response = connection.getresponse()
            status = response.status
            if not 200 <= status < 300:
                state = 'upstream_http_error'
                raise Rejected(state)
            if response.headers.get_content_type() != 'text/event-stream':
                raise Rejected('upstream_not_sse')
            if response.headers.get('Content-Encoding', 'identity').lower() != 'identity':
                raise Rejected('upstream_content_encoding')
            self.send_response(status)
            self.send_header('Content-Type', response.headers.get('Content-Type'))
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'close')
            self.end_headers()
            sent_headers = True
            while True:
                chunk = response.read1(4096)
                if not chunk:
                    break
                hasher.update(chunk)
                byte_count += len(chunk)
                if byte_count > MAX_RESPONSE:
                    raise Rejected('response_body_limit')
                parser.feed(chunk)
                self.wfile.write(chunk)
                self.wfile.flush()
            state, error = parser.state, parser.error_code
            if not parser.terminal:
                error = 'incomplete_stream'
                ledger.error(trial, error, attempt=attempt)
        except (Deadline, TimeoutError, socket.timeout):
            state, error = 'deadline', 'deadline'
            ledger.error(trial, error, attempt=attempt)
            if not sent_headers:
                with contextlib.suppress(OSError):
                    self.reply(504, error)
        except Rejected as exc:
            error = str(exc)
            state = 'upstream_http_error' if state == 'upstream_http_error' else error
            ledger.error(trial, error, attempt=attempt)
            if not sent_headers:
                with contextlib.suppress(OSError):
                    self.reply(502, error)
        except (OSError, http.client.HTTPException):
            error = 'transport_error'
            state = parser.state if parser.terminal else 'transport_error'
            ledger.error(trial, error, attempt=attempt)
            if not sent_headers:
                with contextlib.suppress(OSError):
                    self.reply(502, error)
        finally:
            if connection is not None:
                connection.close()
            ledger.finish(attempt, state, status, error, hasher.hexdigest(), byte_count,
                          time.monotonic() - started)


def token_value(args):
    if args.token_file:
        path = Path(args.token_file)
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
            raise ValueError('proxy_token_file_must_be_regular_0600')
        value = path.read_text().strip()
    else:
        value = os.environ.get('NUMI_PROXY_TOKEN', '').strip()
    if len(value) < 32 or not value.isascii() or any(c.isspace() for c in value):
        raise ValueError('proxy_token_must_be_32_or_more_opaque_ascii_characters')
    return value


def live_key():
    # This existing helper is called only in the explicit --live branch.
    helper_path = Path(__file__).resolve().parents[4] / 'tools' / 'api_smoke.py'
    spec = importlib.util.spec_from_file_location('numi_existing_credential_helper', helper_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    config = module.load_config()
    if config.get('base_url', '').rstrip('/') + '/v1/responses' != ENDPOINT:
        raise ValueError('credential_endpoint_mismatch')
    return config['api_key']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--live', action='store_true')
    modes.add_argument('--offline-upstream')
    modes.add_argument('--status', action='store_true')
    parser.add_argument('--ledger', type=Path, default=ROOT / 'live-ledger.sqlite3')
    parser.add_argument('--trial-id')
    parser.add_argument('--token-file', type=Path)
    parser.add_argument('--bind', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=18732)
    parser.add_argument('--deadline-seconds', type=float, default=90)
    parser.add_argument('--lifetime-seconds', type=float, default=600)
    args = parser.parse_args()
    os.umask(0o077)
    if args.status:
        print(json.dumps(Ledger(args.ledger, create=False).snapshot(), ensure_ascii=False))
        return
    if not args.trial_id or not re.fullmatch(r'[A-Za-z0-9_.-]{1,100}', args.trial_id):
        raise ValueError('invalid_trial_id')
    if not 0 < args.deadline_seconds <= 90 or not 0 < args.lifetime_seconds <= 3600:
        raise ValueError('invalid_deadline_or_lifetime')
    if args.bind not in ('127.0.0.1', '0.0.0.0'):
        raise ValueError('bind_must_be_loopback_or_explicit_docker_access')
    if args.live:
        upstream = ENDPOINT
    else:
        target = urlsplit(args.offline_upstream)
        if (target.scheme != 'http' or target.hostname != '127.0.0.1' or
                target.path != '/v1/responses' or target.query or target.fragment or
                target.username or target.password or not target.port):
            raise ValueError('offline_upstream_must_be_loopback_responses')
        upstream = args.offline_upstream
    token = token_value(args)
    ledger = Ledger(args.ledger, mode='live' if args.live else 'offline')
    key = live_key() if args.live else 'offline-upstream-fixture-key'
    server = HTTPServer((args.bind, args.port), ProxyHandler)
    server.ledger, server.trial_id, server.token = ledger, args.trial_id, token
    server.upstream, server.upstream_key = upstream, key
    server.deadline_seconds = args.deadline_seconds
    server.expires = time.monotonic() + args.lifetime_seconds
    server.timeout = min(0.25, args.lifetime_seconds)
    def expire(signum, frame):
        raise Deadline('wall_clock_deadline')
    def stop(signum, frame):
        raise SystemExit(0)
    signal.signal(signal.SIGALRM, expire)
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print(json.dumps({'event': 'ready', 'port': server.server_port, 'bind': args.bind,
                      'trial_id': args.trial_id, 'mode': 'live' if args.live else 'offline',
                      'lifetime_seconds': args.lifetime_seconds}), flush=True)
    try:
        while time.monotonic() < server.expires:
            server.handle_request()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        server.server_close()


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as exc:
        # Do not print arbitrary exception strings, which can contain inputs or secrets.
        print(json.dumps({'event': 'fatal', 'error_class': type(exc).__name__}), file=sys.stderr)
        sys.exit(2)
