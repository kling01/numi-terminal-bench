#!/usr/bin/env python3
"""Export only final, independently checked TSK-20261204-333 public results.

Inputs are FINAL_RECOMPUTE.json, its hash-bound FINAL_QA_VERDICT.json, and
the actual tool traces individually hash-bound by that verdict. No model calls,
rescoring, historical renderer, or source/task mutation occurs. Existing outputs
are never replaced. Shell commands and outputs are represented by metadata only.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile


ROOT = Path(__file__).resolve().parents[1]
TASK_ID = 'TSK-20261204-333'
EXPECTED_TASKS = {f'coin-id-{n:03d}' for n in range(1, 24) if n != 4}
EXPECTED_MODELS = {('sidereus', 'gpt-6.2-sol'), ('sidereus', 'gpt-6.2-astra'),
                   ('sidereus', 'gpt-6-sol'), ('sidereus', 'gpt-5.6-luna'),
                   ('deepseek_official', 'deepseek-flash'),
                   ('stepfun', 'step-5'), ('stepfun', 'step-3.7-flash')}
OUTPUT_NAMES = ('research_results.json', 'research_tool_events.json')
INTEGER_FIELDS = ('image_views', 'shell_calls', 'attempts', 'dispatch_reservations',
                  'http_dispatches', 'input_tokens', 'output_tokens', 'total_tokens')
BOARD_INTEGERS = ('planned_tasks', 'recorded_trials', 'covered_tasks',
                  'valid_answer_files', 'exception_trials', 'model_mismatch_trials',
                  'total_tokens', 'api_attempts', 'http_dispatches', 'dispatch_reservations')
HASH = re.compile(r'[0-9a-f]{64}\Z')
LABEL = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z')
UNSAFE_TEXT = re.compile(
    r'(?:^|[\s\"\'(])(?:/|[A-Za-z]:\\)|(?:https?|file)://|data:'
    r'|\b(?:sk-[A-Za-z0-9_-]{8,}|Bearer\s+\S+|api[_-]?key|encrypted_content)'
    r'|[A-Za-z0-9+/=_-]{80,}', re.I)
DIAGNOSTIC_PATTERNS = {
    'missing_command:curl': r'curl: (?:command )?not found',
    'missing_command:wget': r'wget: (?:command )?not found',
    'missing_command:file': r'file: (?:command )?not found',
    'missing_command:convert': r'convert: (?:command )?not found',
    'missing_command:identify': r'identify: (?:command )?not found',
    'missing_module:PIL': r'No module named [\'\"]PIL[\'\"]',
    'missing_module:cv2': r'No module named [\'\"]cv2[\'\"]',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode('utf-8')


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key in evidence')
        result[key] = value
    return result


def parse_json(raw):
    def invalid_constant(value):
        raise ValueError('Nonfinite JSON number in evidence')
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def read_json(path):
    require(path.is_file() and not path.is_symlink(), 'Missing or nonregular evidence: ' + path.name)
    try:
        raw = path.read_bytes()
        return parse_json(raw), raw
    except (OSError, UnicodeError, RecursionError) as exc:
        raise ValueError('Unreadable evidence: ' + path.name) from exc


def integer(value, field, minimum=0):
    require(type(value) is int and value >= minimum, 'Invalid integer: ' + field)
    return value


def boolean(value, field, nullable=False):
    require(type(value) is bool or (nullable and value is None), 'Invalid boolean: ' + field)
    return value


def label(value, field, nullable=False):
    if nullable and value is None:
        return None
    require(isinstance(value, str) and LABEL.fullmatch(value) and not UNSAFE_TEXT.search(value),
            'Unsafe or invalid public identifier: ' + field)
    return value


def metric(value, field, nullable=False):
    if nullable and value is None:
        return None
    require(type(value) in (int, float) and math.isfinite(value) and value in (0, 1),
            'Invalid binary score: ' + field)
    return value


def public_answer(value):
    """Retain only a short answer field, never arbitrary malformed answer objects."""
    raw = canonical(value)
    answer, redacted = None, False
    if isinstance(value, dict):
        answer = {}
        redacted = bool(set(value) - {'coin_type'})
        if 'coin_type' in value:
            name = value['coin_type']
            if isinstance(name, str) and len(name) <= 256 and not UNSAFE_TEXT.search(name) and '\n' not in name and '\r' not in name:
                answer['coin_type'] = name
            elif name is None or type(name) in (bool, int, float):
                answer['coin_type'] = name
            else:
                answer, redacted = None, True
    elif value is not None:
        redacted = True
    return {'answer': answer, 'answer_redacted': redacted,
            'answer_value_sha256': sha(raw), 'answer_value_bytes': len(raw)}


def public_usage(value):
    """Flatten numeric usage; provider attribution can contain private content."""
    if not isinstance(value, dict):
        return {}
    output = {}
    names = {'input_tokens': ('input_tokens', 'prompt_tokens'),
             'output_tokens': ('output_tokens', 'completion_tokens'),
             'total_tokens': ('total_tokens',)}
    for destination, candidates in names.items():
        for source in candidates:
            if source in value:
                if type(value[source]) is int and value[source] >= 0:
                    output[destination] = value[source]
                break
    for source, field, destination in (
            ('input_tokens_details', 'cached_tokens', 'cached_input_tokens'),
            ('prompt_tokens_details', 'cached_tokens', 'cached_input_tokens'),
            ('output_tokens_details', 'reasoning_tokens', 'reasoning_tokens'),
            ('completion_tokens_details', 'reasoning_tokens', 'reasoning_tokens')):
        detail = value.get(source)
        if isinstance(detail, dict) and type(detail.get(field)) is int and detail[field] >= 0:
            output.setdefault(destination, detail[field])
    return output


def public_response(response):
    require(isinstance(response, dict), 'Invalid response record')
    status = response['http_status']
    require(status is None or (type(status) is int and 100 <= status <= 599), 'Invalid HTTP status')
    return {'attempt': integer(response['attempt'], 'response.attempt', 1),
            'http_status': status,
            'http_dispatch_started': boolean(response['http_dispatch_started'], 'http_dispatch_started', True),
            'returned_model': label(response['returned_model'], 'returned_model', True),
            'model_match': boolean(response['model_match'], 'model_match', True),
            'usage': public_usage(response.get('usage')),
            'transport_error_present': bool(response.get('transport_error'))}


def network_indicators(command):
    """Conservative command-text indicators, never a claim of retrieval success."""
    indicators = []
    for executable in ('curl', 'wget'):
        if re.search(r'(?:^|[;&|\n])\s*(?:/[\w./-]+/)?' + executable + r'\b', command):
            indicators.append(executable)
    if re.search(r'(?:^|[;&|\n])\s*python(?:3(?:\.\d+)?)?\b', command) and re.search(
            r'\b(?:requests|httpx)\.(?:get|post|request|head|Session|Client)\s*\('
            r'|\b(?:urlopen|urlretrieve)\s*\(', command):
        indicators.append('python_http_client')
    return indicators


def public_event(event, index, logical_requests, attempts):
    require(isinstance(event, dict), 'Invalid tool event')
    require(event['step'] == index, 'Nonsequential tool steps')
    step = integer(event['step'], 'tool.step', 1)
    logical = integer(event['logical_request'], 'tool.logical_request', 1)
    attempt = integer(event['api_attempt'], 'tool.api_attempt', 1)
    require(logical <= logical_requests and attempt <= attempts, 'Tool event exceeds request counters')
    tool = event['tool']
    require(isinstance(tool, str), 'Invalid tool name')
    args, output = event['arguments'], event.get('output')
    require(isinstance(args, str) and isinstance(output, str), 'Invalid tool evidence strings')
    result = {'step': step, 'logical_request': logical, 'api_attempt': attempt,
              'tool': tool if tool in ('shell', 'view_image', 'finish') else 'other',
              'status': label(event['status'], 'tool.status'),
              'arguments_bytes': len(args.encode()), 'arguments_sha256': sha(args.encode()),
              'output_bytes': len(output.encode()), 'output_sha256': sha(output.encode())}
    if result['tool'] == 'other':
        result['tool_name_sha256'] = sha(tool.encode())
    if tool == 'shell':
        try:
            arguments = parse_json(args)
        except (ValueError, TypeError, RecursionError):
            arguments = None
        command = arguments.get('command') if isinstance(arguments, dict) else None
        indicators = network_indicators(command) if isinstance(command, str) else []
        result.update(network_command_detected=bool(indicators), network_indicators=indicators,
                      network_evidence='attempted' if indicators else 'not_detected',
                      category='network_attempt' if indicators else 'shell_other',
                      output_diagnostic_markers=[name for name, pattern in DIAGNOSTIC_PATTERNS.items()
                                                 if re.search(pattern, output)])
        try:
            parsed = parse_json(output)
        except (ValueError, TypeError, RecursionError):
            parsed = None
        if isinstance(parsed, dict) and type(parsed.get('return_code')) is int:
            result['shell_return_code'] = parsed['return_code']
    elif tool == 'view_image':
        result['category'] = 'image_view'
        image = event.get('image')
        if isinstance(image, dict):
            require(image.get('media_type') in ('image/jpeg', 'image/png', 'image/webp', 'image/gif'),
                    'Unexpected image media type')
            require(isinstance(image.get('sha256'), str) and HASH.fullmatch(image['sha256']), 'Invalid image hash')
            result['image'] = {'media_type': image['media_type'], 'sha256': image['sha256'],
                               'bytes': integer(image['bytes'], 'image.bytes')}
    else:
        result['category'] = result['tool']
    return result


def trace_export(row, diagnostic, jobs_root):
    trial = Path(row['trial']).resolve()
    require(trial.parent.parent == jobs_root and 'probe' not in trial.parent.name.lower(),
            'Trial is outside the formal jobs scope')
    trial_id = label(trial.name, 'trial_id')
    require(trial_id.startswith(row['task_id'] + '__'), 'Trial/task identity mismatch')
    require(diagnostic['trial_id'] == trial_id, 'QA diagnostic/trial identity mismatch')
    require('tool_trace_sha256' in diagnostic, 'QA is missing the tool trace hash binding')
    expected = diagnostic['tool_trace_sha256']
    path = trial / 'agent/tool_trace.json'
    require(path.resolve().is_relative_to(trial), 'Tool trace escapes its trial')
    if expected is None:
        require(not path.exists() and not path.is_symlink(), 'QA bound an absent trace but a file now exists')
        require(row['image_views'] == row['shell_calls'] == 0, 'Missing trace conflicts with tool counters')
        trace, status, count = [], 'missing', None
    else:
        require(isinstance(expected, str) and HASH.fullmatch(expected), 'Invalid bound tool trace hash')
        trace, raw = read_json(path)
        require(sha(raw) == expected, 'Tool trace hash mismatch')
        require(isinstance(trace, list), 'Tool trace is not a list')
        require(sum(e.get('tool') == 'view_image' and e.get('status') == 'ok' for e in trace) == row['image_views'],
                'Image-view count differs from recomputation')
        require(sum(e.get('tool') == 'shell' for e in trace) == row['shell_calls'],
                'Shell count differs from recomputation')
        status, count = 'present', len(trace)
    events = [public_event(e, i, diagnostic['logical_requests'], row['attempts'])
              for i, e in enumerate(trace, 1)]
    return {'task_id': row['task_id'], 'provider': row['provider'], 'model': row['model'],
            'trial_id': trial_id, 'tool_trace_sha256': expected, 'trace_status': status,
            'tool_calls': count, 'events': events}


def public_trial(row, diagnostic, trace):
    output = {key: row[key] for key in ('task_id', 'model', 'provider')}
    output.update({key: integer(row[key], key) for key in INTEGER_FIELDS})
    output.update(score=metric(row['score'], 'score'),
                  official_score=metric(row['official_score'], 'official_score', True),
                  schema_valid=boolean(row['schema_valid'], 'schema_valid'),
                  separate_verifier=boolean(row['separate_verifier'], 'separate_verifier'),
                  model_mismatch=boolean(row['model_mismatch'], 'model_mismatch'),
                  answer_outcome=label(row['answer_outcome'], 'answer_outcome'),
                  agent_status=label(row['agent_status'], 'agent_status', True),
                  trial_id=trace['trial_id'], logical_requests=diagnostic['logical_requests'],
                  transport_attempts=diagnostic['transport_attempts'], tool_calls=trace['tool_calls'],
                  tool_trace_status=trace['trace_status'], tool_trace_sha256=trace['tool_trace_sha256'])
    require(not row['model_mismatch'], 'Unresolved returned-model mismatch')
    require(row['official_score'] is None or row['official_score'] == row['score'], 'Verifier/recomputed reward mismatch')
    output['official_verifier_status'] = 'reward_missing' if row['official_score'] is None else 'reward_recorded'
    exception = row['exception']
    require(exception is None or isinstance(exception, dict), 'Invalid exception metadata')
    output['exception_type'] = label((exception or {}).get('exception_type'), 'exception_type', True)
    output['has_harbor_exception'] = bool(exception)
    output.update(public_answer(row['answer']))
    responses = row['responses']
    require(isinstance(responses, list) and len(responses) == row['attempts'], 'Response count mismatch')
    output['responses'] = [public_response(response) for response in responses]
    require([x['attempt'] for x in output['responses']] == list(range(1, row['attempts'] + 1)),
            'Duplicate or missing transport attempts')
    require(row['dispatch_reservations'] == row['attempts'], 'Dispatch reservation count mismatch')
    require(sum(x['http_dispatch_started'] is True for x in output['responses']) == row['http_dispatches'],
            'HTTP dispatch count mismatch')
    require(not any(x['model_match'] is False for x in output['responses']), 'Unresolved response model mismatch')
    return output


def checked_boards(audit, verdict, rows):
    def index_boards(value):
        require(isinstance(value, list), 'Invalid model leaderboard')
        index = {}
        for board in value:
            key = (board['provider'], board['model'])
            require(key in EXPECTED_MODELS and key not in index, 'Duplicate or unexpected leaderboard model')
            index[key] = board
        require(set(index) == EXPECTED_MODELS, 'Incomplete model leaderboard')
        return index
    original, checked = index_boards(audit['models']), index_boards(verdict['models'])
    result = []
    for provider, model in sorted(EXPECTED_MODELS):
        subset = [r for r in rows if (r['provider'], r['model']) == (provider, model)]
        correct = sum(r['score'] for r in subset)
        board = {'provider': provider, 'model': model, 'planned_tasks': 22, 'recorded_trials': 22,
                 'covered_tasks': 22, 'missing_tasks': [], 'correct': correct,
                 'rate_over_planned': correct / 22,
                 'valid_answer_files': sum(r['schema_valid'] and isinstance(r['answer'], dict)
                                           and 'coin_type' in r['answer'] for r in subset),
                 'status_counts': dict(Counter(str(r['agent_status']) for r in subset)),
                 'exception_trials': sum(bool(r['exception']) for r in subset),
                 'model_mismatch_trials': sum(r['model_mismatch'] for r in subset),
                 'total_tokens': sum(r['total_tokens'] for r in subset),
                 'api_attempts': sum(r['attempts'] for r in subset),
                 'http_dispatches': sum(r['http_dispatches'] for r in subset),
                 'dispatch_reservations': sum(r['dispatch_reservations'] for r in subset)}
        for source in (original[(provider, model)], checked[(provider, model)]):
            for field, expected in board.items():
                require(field in source and source[field] == expected, 'Model aggregate disagrees with final trial rows: ' + field)
            for field in BOARD_INTEGERS:
                integer(source[field], 'model.' + field)
        result.append(board)
    return sorted(result, key=lambda b: (-b['correct'], b['provider'], b['model']))


def export_results(qa_dir, output_dir):
    qa_dir, output_dir = Path(qa_dir).resolve(), Path(output_dir).resolve()
    targets = [output_dir / name for name in OUTPUT_NAMES]
    require(not any(path.exists() or path.is_symlink() for path in targets), 'Research export already exists; refusing overwrite')
    try:
        audit, audit_raw = read_json(qa_dir / 'FINAL_RECOMPUTE.json')
        verdict, verdict_raw = read_json(qa_dir / 'FINAL_QA_VERDICT.json')
        require(isinstance(audit, dict) and isinstance(verdict, dict), 'Invalid final evidence objects')
        require(audit.get('status') == 'PASS_RECOMPUTATION' and audit.get('issues') == [],
                'Final recomputation has not passed')
        require(verdict.get('status') == 'PASS_INDEPENDENT_NUMERIC_QA' and verdict.get('errors') == [],
                'Final independent QA has not passed')
        require(verdict.get('task_id') == TASK_ID and verdict.get('formal_trials') == 154
                and verdict.get('expected_trials') == 154 and verdict.get('probe_results_included') is False,
                'QA does not bind the complete formal 333 run')
        require(verdict.get('recomputation_sha256') == sha(audit_raw), 'Final recomputation hash does not match QA')
        rows = audit['trials']
        require(isinstance(rows, list) and len(rows) == 154, 'Expected exactly 154 trial rows')
        coverage = Counter((r['provider'], r['model'], r['task_id']) for r in rows)
        expected = {(p, m, t) for p, m in EXPECTED_MODELS for t in EXPECTED_TASKS}
        require(set(coverage) == expected and all(count == 1 for count in coverage.values()),
                'Incomplete, duplicate, or out-of-scope 7 x 22 coverage')
        diagnostics = verdict['diagnostics']
        require(isinstance(diagnostics, list) and len(diagnostics) == 154, 'Incomplete QA diagnostics')
        diag_map = {}
        for diagnostic in diagnostics:
            key = (diagnostic['provider'], diagnostic['model'], diagnostic['task_id'])
            require(key in expected and key not in diag_map, 'Duplicate or unexpected QA diagnostic')
            diag_map[key] = diagnostic
        require(set(diag_map) == expected, 'Incomplete QA diagnostic coverage')
        trials, tool_trials = [], []
        for row in sorted(rows, key=lambda r: (r['provider'], r['model'], r['task_id'])):
            diagnostic = diag_map[(row['provider'], row['model'], row['task_id'])]
            logical = integer(diagnostic['logical_requests'], 'logical_requests')
            transport = integer(diagnostic['transport_attempts'], 'transport_attempts')
            require(logical <= transport <= 30 and logical <= 24 and transport == row['attempts'],
                    'QA request counters disagree or exceed the frozen budget')
            require(diagnostic['answer_outcome'] == row['answer_outcome']
                    and diagnostic['agent_status'] == row['agent_status']
                    and diagnostic['has_harbor_exception'] is bool(row['exception']),
                    'QA trial diagnostics disagree with recomputation')
            trace = trace_export(row, diagnostic, (qa_dir.parent / 'jobs').resolve())
            trials.append(public_trial(row, diagnostic, trace))
            tool_trials.append(trace)
        require(len({r['trial_id'] for r in trials}) == 154, 'Duplicate trial identifiers')
        models = checked_boards(audit, verdict, rows)
        for model in models:
            subset = [r for r in trials if (r['provider'], r['model']) == (model['provider'], model['model'])]
            model['logical_requests'] = sum(r['logical_requests'] for r in subset)
            model['input_tokens'] = sum(r['input_tokens'] for r in subset)
            model['output_tokens'] = sum(r['output_tokens'] for r in subset)
            model['official_reward_missing_trials'] = sum(r['official_score'] is None for r in subset)
        bindings = {'FINAL_RECOMPUTE.json': sha(audit_raw), 'FINAL_QA_VERDICT.json': sha(verdict_raw)}
        data = {'version': '0.4.0', 'task_id': TASK_ID,
                'metric': 'Open-internet terminal-agent exact-alias task success',
                'sample_status': '22 selected development tasks; coin-id-004 excluded; labels pending expert adjudication',
                'source_sha256': bindings, 'models': models, 'trials': trials,
                'observed_peak_http_intervals': integer(audit['observed_peak_http_intervals'], 'peak_http_intervals'),
                'http_status_counts': dict(sorted(Counter(str(r['http_status']) for t in trials for r in t['responses']).items())),
                'transport_error_dispatches': sum(r['transport_error_present'] for t in trials for r in t['responses']),
                'limits': ['Provider-reported model identity is not independently verified.',
                           'Exact-alias misses may include acceptable unlisted synonyms.',
                           'One attempt per selected specimen; no population-ranking or repeat-run uncertainty claim.',
                           'Multiple execution factors changed; differences are not a single-factor causal estimate.',
                           'No authenticity evaluation was run.',
                           'Network command indicators establish attempted activity, not successful retrieval or evidence use.']}
        events = {'version': '0.4.0', 'task_id': TASK_ID, 'source_sha256': bindings,
                  'export_policy': 'Hash-bound actual tool traces; commands, arguments, outputs, request bodies, model reasoning, and image bytes omitted.',
                  'network_policy': 'Heuristic command indicators mean attempted activity only; absence of an indicator does not prove no network access.',
                  'trials': tool_trials}
        blobs = [json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False).encode() + b'\n'
                 for value in (data, events)]
    except (KeyError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError('Final evidence does not match the supported 333 schema') from exc
    # Prepare both validated exports before creating either public filename.
    # Exclusive hard links avoid silently replacing another publisher's output.
    output_dir.mkdir(parents=True, exist_ok=True)
    created = []
    with tempfile.TemporaryDirectory(prefix='.numi-export-', dir=output_dir) as directory:
        try:
            for name, blob in zip(OUTPUT_NAMES, blobs):
                (Path(directory) / name).write_bytes(blob)
            for target in targets:
                os.link(Path(directory) / target.name, target)
                created.append(target)
        except OSError:
            for target in created:
                target.unlink()
            raise
    return {'models': 7, 'trials': 154, 'source_sha256': bindings,
            'outputs': {path.name: sha(blob) for path, blob in zip(targets, blobs)}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--qa-dir', type=Path, default=ROOT / 'reports/release' / TASK_ID / 'qa')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'data')
    args = parser.parse_args(argv)
    try:
        result = export_results(args.qa_dir, args.output_dir)
    except (ValueError, OSError) as exc:
        parser.exit(2, 'Export refused: ' + str(exc) + '\n')
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
