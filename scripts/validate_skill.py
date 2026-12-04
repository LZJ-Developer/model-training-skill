#!/usr/bin/env python3
"""Validate packaging and eval structure, never claim model/agent behavior passed."""
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

import yaml


# Local dependencies and generated runs are not part of this skill package.
# Prune traversal rather than scanning potentially huge environments first.
LOCAL_DIRS = {'.git', '.venv', 'venv', '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache'}
ROOT_OUTPUT_DIRS = {'work', 'outputs', 'runs', 'checkpoints', 'data', 'build', 'dist'}


def markdown_sources(root):
    for current, dirs, files in os.walk(root):
        current = Path(current)
        excluded = LOCAL_DIRS | (ROOT_OUTPUT_DIRS if current == root else set())
        dirs[:] = sorted(name for name in dirs if name not in excluded)
        for name in sorted(files):
            if name.endswith('.md'):
                yield current / name


def validate(root):
    root = Path(root).resolve()
    errors = []
    entry = root / 'SKILL.md'
    if not entry.is_file():
        return ['Missing SKILL.md']
    text = entry.read_text(encoding='utf-8')
    match = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    try:
        meta = yaml.safe_load(match.group(1)) if match else None
        if not isinstance(meta, dict):
            errors.append('SKILL.md requires a YAML mapping frontmatter')
        else:
            name = meta.get('name', '')
            if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
                errors.append('Invalid skill name')
            desc = meta.get('description')
            if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
                errors.append('Invalid description')
            if set(meta) - {'name', 'description', 'license', 'compatibility', 'allowed-tools', 'metadata'}:
                errors.append('Unsupported frontmatter key')
    except yaml.YAMLError as exc:
        errors.append(f'Invalid YAML: {exc}')
    # Standard requires the install folder to match name. A Git checkout may use
    # the repository name; README documents copying it to model-training.
    if len(text.splitlines()) > 500:
        errors.append('Entrypoint exceeds the recommended 500-line budget')
    for source in markdown_sources(root):
        for target in re.findall(r'\]\(([^\s)]+)\)', source.read_text(encoding='utf-8')):
            link = urlsplit(target)
            if link.scheme or link.netloc or not link.path:
                continue
            dest = (source.parent / unquote(link.path)).resolve()
            if not dest.is_relative_to(root) or not dest.is_file():
                errors.append(f'{source.relative_to(root)}: missing/escaping link {target}')
    for path in sorted((root / 'evals').glob('*.json')):
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data, dict) or not isinstance(data.get('cases'), list) or not data['cases']:
                raise ValueError('expected nonempty cases list')
            seen = set()
            for case in data['cases']:
                if not isinstance(case, dict):
                    raise ValueError('case must be an object')
                case_id = case.get('id')
                if not isinstance(case_id, str) or not case_id or case_id in seen:
                    raise ValueError('missing/duplicate case id')
                seen.add(case_id)
                if not isinstance(case.get('request'), str) or not case['request'].strip():
                    raise ValueError(f'{case_id}: missing request')
                rubric = case.get('rubric')
                if not isinstance(rubric, list) or not rubric or not all(isinstance(x, str) and x.strip() for x in rubric):
                    raise ValueError(f'{case_id}: invalid rubric')
        except (ValueError, TypeError) as exc:
            errors.append(f'{path.relative_to(root)}: {exc}')
    return errors


if __name__ == '__main__':
    problems = validate(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    for problem in problems:
        print(problem, file=sys.stderr)
    if not problems:
        print('PASS: skill metadata, local file links, and eval structure (behavior not evaluated)')
    sys.exit(bool(problems))
