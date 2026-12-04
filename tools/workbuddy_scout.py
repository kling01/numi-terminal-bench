#!/usr/bin/env python3
"""Historical personal-Harness scout; not required for benchmark evaluation.

Run one bounded, public-web-only WorkBuddy wave with exact-model receipts.
An installed external research Harness is required.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import threading
import time

sys.dont_write_bytecode = True
SOURCE = Path(os.environ.get('NUMI_WORKBUDDY_SUPERVISOR', str(Path.home() / 'Desktop/iclr/research_harness/adapters/workbuddy_overnight_supervisor.py')))
spec = importlib.util.spec_from_file_location('workbuddy_supervisor', SOURCE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

ROOT = Path(__file__).resolve().parents[1]
TASK = 'TSK-20261204-320'
RESERVATION = 'RSV-20261204-0eefa8a87c45'
RUN = ROOT / 'inbox/workbuddy' / (TASK + '-wave01')
REPORT = ROOT / 'reports/workbuddy_status.json'
CLI = Path('/Applications/WorkBuddy.app/Contents/Resources/app.asar.unpacked/cli/bin/codebuddy')
MODEL = 'glm-5.3'
LANES = {
    'WB-GUWAN-01': '新疆罕见钱币：大历元宝、建中通宝、高昌吉利、龟兹五铢、汉佉二体钱及其他少见种类；仅博物馆逐件馆藏、官方考古报告、原始学术论文。区分出土地、铸造地、铸造机构，不把地方铸币写成独立政权，不凭搜索稀少推定发行量。',
    'WB-GUWAN-02': '中国各地博物馆少见古钱：残币、异体字、特殊书体、地方政权币、小众民族文字币；优先此前未覆盖的地方馆逐件数字藏品，必须有具体藏品名称和详情页。避免泛泛的馆名列表。',
    'WB-GUWAN-03': '权威拍卖古钱逐件页面，优先新疆、罕见币；保留拍卖行、拍品号、拍卖日期、成交或流拍或未售的明确证据、照片、第三方评级机构及证书编号。估价不是成交价，评级不等于已核验证书。没有独立鉴定证据就写未核验。',
    'WB-GUWAN-04': '权威明确判假的古玩和假币实物案例：NGC Counterfeit Detection、PCGS、博物馆或鉴定实验室原始论文，范围不限新疆、不限中国币。必须是机构明确判假或明确现代复制品，不能把无认证、低价、流拍当假。争取10条具体实物图案例。记录 exact_negative_evidence（原文短句或明确段落定位）、object_status（modern_replica/intentional_forgery/unknown/not_applicable，不得将现代复制品自动等同恶意造假）、real_photo_pairing（有没有真品和赝品真实照片及能否配对）、label_leakage（图片内真假文字/评级盒/水印是否泄漏答案）、commercial_use_status（图片许可是否明确允许商用）。'
}
FIELDS = ('source_url', 'name', 'institution', 'source_type', 'image_available',
          'source_date', 'sale_evidence', 'rights_status', 'verification_status',
          'access_claim', 'evidence_excerpt', 'exact_negative_evidence', 'object_status',
          'real_photo_pairing', 'label_leakage', 'commercial_use_status')


def sanitize(value):
    if isinstance(value, dict):
        return {k: ('[REDACTED]' if re.search(r'^(authorization|api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret)$', k, re.I) else sanitize(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [sanitize(x) for x in value]
    if isinstance(value, str):
        value = re.sub(r'Bearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer [REDACTED]', value, flags=re.I)
        value = re.sub(r'\bsk-[A-Za-z0-9_-]{16,}', '[REDACTED]', value)
        value = re.sub(r'(?i)((?:api[_-]?key|access[_-]?token|refresh[_-]?token|authorization|password|secret)[\s"\x27]*[:=][\s"\x27]*)[^\s,"\x27&}]+', r'\1[REDACTED]', value)
    return value


def safe_bytes(value):
    text = value.decode('utf-8', errors='replace')
    try:
        return (json.dumps(sanitize(json.loads(text)), ensure_ascii=False, indent=2) + '\n').encode()
    except json.JSONDecodeError:
        return sanitize(text).encode()


def inspect_response(stdout, stderr, exit_code):
    try:
        parsed = base.parse_cli_json(stdout)
    except (ValueError, TypeError, UnicodeDecodeError):
        parsed = {}
    error_text = stderr.decode('utf-8', errors='replace')
    if parsed.get('is_error') or exit_code != 0:
        error_text += ' ' + str(parsed.get('result_text') or '')
    status = 'success'
    if re.search(r'insufficient.*(?:quota|credit|balance)|quota.*(?:exceed|exhaust)|额度不足|积分不足|余额不足|配额.*(?:不足|耗尽)|购买积分', error_text, re.I):
        status = 'quota_unavailable'
    elif re.search(r'authentication required|not logged in|please.*login|请.*登录|unauthorized', error_text, re.I):
        status = 'authentication_required'
    elif parsed.get('models') and parsed['models'] != [MODEL]:
        status = 'model_mismatch'
    elif parsed.get('models') != [MODEL]:
        status = 'model_unconfirmed'
    elif exit_code != 0 or parsed.get('is_error') is not False:
        status = 'cli_failure'
    return {'status': status, **parsed}


def parse_candidates(value):
    text = value.strip()
    if text.startswith('```'):
        text = text.split('\n', 1)[1].rsplit('```', 1)[0].strip()
    payload = json.loads(text)
    if payload.get('verification_status') != 'unverified':
        raise ValueError('Scout cannot self-verify')
    records = payload.get('candidates')
    if not isinstance(records, list) or len(records) > 12:
        raise ValueError('Invalid candidates list')
    for row in records:
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) for k in FIELDS):
            raise ValueError('Missing candidate fields')
        if row['verification_status'] != 'unverified':
            raise ValueError('Scout cannot self-verify')
        if not re.match(r'^https?://', row['source_url']):
            raise ValueError('Candidate requires absolute public URL')
    return payload


def prompt_for(worker):
    return (
        f'你是公开网页资料侦察员 {worker}。任务：{LANES[worker]}\n'
        '使用 WebSearch/WebFetch 查找约10条具体单件来源，尽量先找到6条，再补充到10条。'
        '总时间有限，优先明确、准确、可追溯的链接。不使用本地文件、shell、记忆、私密账号、子代理或其他工具。'
        '不得下载图像或提交表单。只做公开网页只读检索。工具不可用时返回空列表并在search_notes说明，禁止凭记忆编造链接。'
        '不同URL不必然是不同文物，记录可能重复。不得把官网可查看图片当成开放再分发许可；没有证据填unknown。'
        '不要虚称打开或核验页面；access_claim注明你实际进行的是搜索摘要还是打开全文。'
        '不管你是否打开网页，所有verification_status都必须为unverified，后续由独立人员核验。'
        '无拍卖背景的sale_evidence写not_applicable，来源日期未知写unknown。image_available用字符串yes/no/unknown。'
        '无明确判假证据的exact_negative_evidence与object_status写not_applicable，不能把未认证物品标成假。其他未知字段写unknown。'
        '只返回JSON对象，外层恰为candidates、search_notes、verification_status。candidates为对象数组，每项包含全部字符串字段：'
        + ', '.join(FIELDS) + '。evidence_excerpt只摘录支持记录的极短文字，不超过20个汉字；禁止长篇转载。'
        '外层verification_status也必须为unverified。不要Markdown围栏。'
    )


def prepare():
    RUN.mkdir(parents=True, exist_ok=True)
    plan = {'task_id': TASK, 'api_first': True, 'model_download_allowed': False,
            'silent_local_fallback_allowed': False,
            'api_guide': str(Path.home() / 'Downloads/api/UNIFIED_API_USAGE_GUIDE.md'),
            'preflight_command': 'task-specific WorkBuddy CLI login/quota/model-equality probe',
            'created_at': base.utc_now(),
            'operations': [{'operation_id': 'MODEL-WORKBUDDY-SCOUT', 'capability': 'generation',
                'access_mode': 'api', 'provider': 'WorkBuddy membership service',
                'endpoint_class': 'bundled CLI native authenticated service', 'requested_model': MODEL,
                'execution_host': 'local MacBook', 'compatibility_status': 'probe_required',
                'model_download': False, 'fallback_policy': 'stop_affected_stage',
                'output_root': str(RUN), 'pi_authorization_ref': None}]}
    base.atomic_json(RUN / 'MODEL_ACCESS_PLAN.json', plan)
    contract = {'task_id': TASK, 'reservation_id': RESERVATION, 'primary_mode': 'Scout',
        'work_priority_mode': 'BACKGROUND_ASSURANCE', 'requested_model': MODEL, 'fallback': False,
        'model_download': False, 'evaluation_accessed': False, 'formal_batch': False,
        'worker_count': 4, 'max_attempts_per_worker': 1, 'timeout_seconds': 450,
        'probe_timeout_seconds': 75, 'max_turns': 16, 'tools': ['WebSearch', 'WebFetch'],
        'output_verification_status': 'unverified', 'reuse_strategy': 'thin_successor_adapter',
        'reuse_source_paths': [str(SOURCE)],
        'changed_components': ['task prompt and record schema', 'bounded single attempts', 'documented lite-wb bundle routing', 'strict MCP isolation'],
        'budget': 'existing WorkBuddy membership only; stop on quota/payment failure; billing visibility recorded from CLI',
        'parallel_plan': {'shared_prerequisites': ['MODEL_ACCESS_PLAN validation', 'exact-model login probe'],
            'max_active_lanes': 4, 'resource_policy': 'one bounded local CLI process per lane; public web only',
            'failure_isolation': 'ordinary failures isolated; quota or model mismatch stops wave',
            'multiple_testing_policy': 'not a scientific evaluation; no score or claim promotion',
            'join_gate': 'terminal receipt for every launched lane; all candidate records unverified',
            'lanes': [{'id': k, 'goal': v, 'output_root': str(RUN / k)} for k, v in LANES.items()]}}
    base.atomic_json(RUN / 'RUN_CONTRACT.json', contract)
    base.atomic_json(RUN / 'ENGINEERING_ADJUSTMENTS.json', {
        'task_id': TASK, 'classification': 'minor_autonomous',
        'problem': 'Bundled CLI ships lite-wb ESM only; default help routing asks for absent headless/full bundle',
        'action': 'Set documented CODEBUDDY_FORCE_LITE_WB_BUNDLE=1 for this process only',
        'validation': 'CLI --help exits 0', 'model_changed': False, 'budget_changed': False})
    print(json.dumps({'prepared': str(RUN)}, ensure_ascii=False))


def run_once(worker, prompt, counters, timeout, probe=False):
    directory = RUN / worker
    directory.mkdir(parents=True, exist_ok=True)
    if (directory / 'RESULT.json').exists():
        raise RuntimeError('Existing terminal receipt; refusing an unrecorded duplicate attempt')
    command = [str(CLI), '--print', '--output-format', 'json', '--tools', '' if probe else 'WebSearch,WebFetch',
        '--permission-mode', 'dontAsk', '--subagent-permission-mode', 'dontAsk', '--model', MODEL,
        '--max-turns', '1' if probe else '16', '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
        '--no-session-persistence', '--setting-sources', '', '--session-id', (TASK + '-' + worker).lower()]
    if not probe:
        command += ['--allowedTools', 'WebSearch', 'WebFetch']
    command += ['--', prompt]
    base.atomic_json(directory / 'REQUEST.json', {'worker_id': worker, 'requested_model': MODEL,
        'session_id': (TASK + '-' + worker).lower(), 'prompt': prompt, 'timeout_seconds': timeout,
        'tools': [] if probe else ['WebSearch', 'WebFetch'], 'started_at': base.utc_now()})
    env = os.environ.copy()
    env['CODEBUDDY_FORCE_LITE_WB_BUNDLE'] = '1'
    started = time.monotonic()
    process = subprocess.Popen(command, cwd=directory, env=env, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=True)
    counters.enter(process)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        stdout, stderr = process.communicate()
    finally:
        counters.leave(process)
    base.atomic_bytes(directory / 'CLI_STDOUT.redacted.json', safe_bytes(stdout))
    base.atomic_bytes(directory / 'CLI_STDERR.redacted.txt', safe_bytes(stderr))
    parsed = inspect_response(stdout, stderr, process.returncode)
    result = {'worker_id': worker, 'status': 'timeout' if timed_out else parsed['status'],
        'requested_model': MODEL, 'returned_models': parsed.get('models', []),
        'exit_code': process.returncode, 'timed_out': timed_out, 'elapsed_seconds': round(time.monotonic() - started, 2),
        'ended_at': base.utc_now(), 'total_cost_usd_reported': parsed.get('total_cost_usd'),
        'billing_visibility': 'CLI total_cost_usd reported; membership debit unverified' if parsed.get('total_cost_usd') is not None else 'not_visible',
        'usage': parsed.get('usage'), 'num_turns': parsed.get('num_turns'), 'candidate_count': 0,
        'verification_status': 'unverified', 'model_download': False, 'fallback': False}
    if result['status'] == 'success' and not probe:
        try:
            records = parse_candidates(parsed.get('result_text') or '')
            base.atomic_json(directory / 'CANDIDATES.unverified.json', sanitize(records))
            result['candidate_count'] = len(records['candidates'])
        except (ValueError, TypeError, AttributeError) as exc:
            result['status'] = 'record_parse_failed'
            result['parse_error'] = str(exc)
    base.atomic_json(directory / 'RESULT.json', result)
    return result


def run_wave():
    if not (RUN / 'MODEL_ACCESS_PLAN.json').exists():
        raise RuntimeError('Prepare and validate the model access plan before live calls')
    counters = base.RuntimeCounters()
    state = {'task_id': TASK, 'reservation_id': RESERVATION, 'run_root': str(RUN),
             'requested_model': MODEL, 'planned_scouts': 4, 'actual_scouts_started': 0,
             'peak_scouts': 0, 'probe_calls': 1, 'status': 'probing', 'results': [],
             'created_at': base.utc_now(), 'fallback': False, 'model_download': False}
    base.atomic_json(REPORT, state)
    probe = run_once('PROBE', '仅返回JSON对象 {"status":"ok"}，不调用任何工具。', counters, 75, probe=True)
    state['probe'] = probe
    if probe['status'] != 'success':
        state['status'] = 'stopped_at_probe'
        base.atomic_json(REPORT, state)
        print(json.dumps(state, ensure_ascii=False))
        return 1
    state['status'] = 'running'
    scout_counters = base.RuntimeCounters()
    state['actual_scouts_started'] = 4
    base.atomic_json(REPORT, state)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(run_once, k, prompt_for(k), scout_counters, 450): k for k in LANES}
        for future in concurrent.futures.as_completed(futures):
            try:
                result = future.result()
            except Exception as exc:
                result = {'worker_id': futures[future], 'status': 'runner_error', 'error': sanitize(str(exc))}
            state['results'].append(result)
            state['peak_scouts'] = scout_counters.snapshot()[1]
            if result['status'] in {'quota_unavailable', 'model_mismatch', 'model_unconfirmed', 'authentication_required'}:
                scout_counters.stop_all()
                state['stop_reason'] = result['status']
            base.atomic_json(REPORT, state)
            print(json.dumps(result, ensure_ascii=False), flush=True)
    state['status'] = 'completed' if all(r['status'] == 'success' for r in state['results']) else 'completed_with_failures'
    state['ended_at'] = base.utc_now()
    state['candidate_count'] = sum(r.get('candidate_count', 0) for r in state['results'])
    state['actual_scouts_started'] = sum((RUN / k / 'REQUEST.json').exists() for k in LANES)
    base.atomic_json(REPORT, state)
    print(json.dumps({'status': state['status'], 'candidate_count': state['candidate_count'], 'report': str(REPORT)}, ensure_ascii=False))
    return 0 if state['status'] == 'completed' else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--run', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
    elif args.run:
        raise SystemExit(run_wave())
    else:
        parser.error('Specify --prepare or --run')
