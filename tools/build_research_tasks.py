#!/usr/bin/env python3
"""Copy a frozen task catalog into the v3 research environment, without downloads.

Only instruction pairing language, agent timeout, and the agent Dockerfile change.
The scorer, expected values, source images, solutions, and verifier environment
are copied byte-for-byte. Existing output is never overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import tempfile


SYSTEM_PACKAGES = ['curl', 'ca-certificates', 'imagemagick']
PYTHON_PACKAGES = ['pillow==12.0.0', 'requests==2.32.5', 'beautifulsoup4==4.14.2']
PAIRING_REPLACEMENTS = (
    ('图中若含正反面或拓片，它们属于同一件样本。', '图中若含正反面或拓片，它们对应同一目录币种。'),
    ('same physical specimen', 'same catalog coin type'),
)


def file_hashes(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file()}


def repair_instruction(text: str) -> str:
    if sum(text.count(old) for old, _ in PAIRING_REPLACEMENTS) != 1:
        raise ValueError('instruction must contain exactly one recognized frozen pairing statement')
    for old, new in PAIRING_REPLACEMENTS:
        text = text.replace(old, new)
    return text


def set_agent_timeout(text: str, seconds: float) -> str:
    if text.count('[agent]\n') != 1:
        raise ValueError('task.toml requires one explicit [agent] section')
    before, agent_and_rest = text.split('[agent]\n', 1)
    agent, marker, rest = agent_and_rest.partition('\n[')
    agent, count = re.subn(r'(?m)^timeout_sec\s*=\s*[^\n]+$',
                           'timeout_sec = ' + str(float(seconds)), agent)
    if count != 1:
        raise ValueError('task.toml requires exactly one agent timeout')
    return before + '[agent]\n' + agent + marker + rest


def add_research_tools(text: str) -> str:
    first, newline, rest = text.partition('\n')
    if not first.startswith('FROM ') or not newline:
        raise ValueError('agent Dockerfile must begin with its frozen FROM line')
    install = (
        'RUN apt-get update && apt-get install -y --no-install-recommends '
        + ' '.join(SYSTEM_PACKAGES) + ' && rm -rf /var/lib/apt/lists/*\n'
        + 'RUN python -m pip install --no-cache-dir ' + ' '.join(PYTHON_PACKAGES) + '\n'
        + 'RUN python -c "import PIL, requests, bs4; assert PIL.__version__ == \'12.0.0\'" '
        + '&& curl --version >/dev/null && convert -version >/dev/null && identify -version >/dev/null\n'
    )
    return first + '\n' + install + rest


def build_research_tasks(source: Path, destination: Path, *, agent_timeout_sec: float = 480,
                         outer_timeout_sec: float = 485) -> dict:
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if source == destination or source in destination.parents or destination in source.parents:
        raise ValueError('source and destination must be separate, nonnested directories')
    if destination.exists():
        raise ValueError('destination already exists; refuse to overwrite a task catalog')
    if not source.is_dir():
        raise ValueError('source task catalog is missing')
    if any(p.is_symlink() for p in source.rglob('*')):
        raise ValueError('source task catalog contains a symlink')
    if not math.isfinite(agent_timeout_sec) or not 0 < agent_timeout_sec <= 480:
        raise ValueError('agent timeout must be positive, finite, and at most 480')
    if not math.isfinite(outer_timeout_sec) or outer_timeout_sec <= agent_timeout_sec:
        raise ValueError('outer timeout must be finite and greater than agent timeout')
    tasks = sorted(p for p in source.iterdir() if p.is_dir() and (p / 'task.toml').is_file())
    if not tasks:
        raise ValueError('source contains no task.toml files')
    edits = {}
    for task in tasks:
        edits[(task / 'instruction.md').relative_to(source).as_posix()] = repair_instruction(
            (task / 'instruction.md').read_text(encoding='utf-8'))
        edits[(task / 'task.toml').relative_to(source).as_posix()] = set_agent_timeout(
            (task / 'task.toml').read_text(encoding='utf-8'), agent_timeout_sec)
        edits[(task / 'environment/Dockerfile').relative_to(source).as_posix()] = add_research_tools(
            (task / 'environment/Dockerfile').read_text(encoding='utf-8'))
    before = file_hashes(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='.research-build-', dir=destination.parent))
    try:
        shutil.copytree(source, stage, dirs_exist_ok=True)
        for relative, text in edits.items():
            (stage / relative).write_text(text, encoding='utf-8')
        after = file_hashes(stage)
        if set(before) != set(after):
            raise ValueError('copy did not preserve the source file set')
        changed = sorted(name for name in before if before[name] != after[name])
        if any(name not in edits for name in changed):
            raise ValueError('unexpected source asset or scorer modification')
        if file_hashes(source) != before:
            raise ValueError('source task catalog changed during copying')
        profile = {
            'generator': 'numi-research-task-successor-v1',
            'source_directory': source.name, 'catalog_task_count': len(tasks),
            'catalog_task_ids': [task.name for task in tasks],
            'agent_timeout_sec': float(agent_timeout_sec),
            'recommended_harbor_agent_timeout_sec': float(outer_timeout_sec),
            'agent_import_path': 'tools.numi_terminal_agent_v3:NumiVisionTerminalAgentV3',
            'system_packages': SYSTEM_PACKAGES, 'python_packages': PYTHON_PACKAGES,
            'pairing_contract': 'same catalog coin type; no same-physical-specimen guarantee',
            'selection_policy': 'catalog only; scored task subset is frozen separately in the job contract',
            'source_file_count': len(before), 'preserved_file_count': len(before) - len(changed),
            'changed_files': changed,
            'source_sha256': before,
            'copied_task_sha256': after,
            'docker_built': False,
        }
        (stage / 'research_profile.json').write_text(
            json.dumps(profile, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        if destination.exists():
            raise ValueError('destination appeared during build; refuse overwrite')
        os.replace(stage, destination)
        return profile
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('tasks_terminal'))
    parser.add_argument('--out', type=Path, default=Path('tasks_research'))
    parser.add_argument('--agent-timeout-sec', type=float, default=480)
    parser.add_argument('--outer-timeout-sec', type=float, default=485)
    args = parser.parse_args()
    try:
        result = build_research_tasks(args.source, args.out, agent_timeout_sec=args.agent_timeout_sec,
                                      outer_timeout_sec=args.outer_timeout_sec)
    except (OSError, ValueError) as exc:
        parser.exit(2, f'build_research_tasks: {exc}\n')
    print(json.dumps({'out': str(args.out.resolve()), 'catalog_tasks': result['catalog_task_count'],
                      'changed_files': len(result['changed_files']),
                      'preserved_files': result['preserved_file_count'],
                      'agent_timeout_sec': result['agent_timeout_sec'],
                      'recommended_harbor_agent_timeout_sec': result['recommended_harbor_agent_timeout_sec'],
                      'docker_built': False}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
