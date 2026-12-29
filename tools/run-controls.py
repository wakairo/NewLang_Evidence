"""Observe fixed inputs through CHECK, ordinary C17, audit, and native GCC."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import time

parser = argparse.ArgumentParser()
parser.add_argument('compiler', type=Path)
parser.add_argument('inputs', type=Path)
parser.add_argument('out', type=Path)
parser.add_argument('trace', type=Path)
params = parser.parse_args()
compiler = params.compiler.resolve(strict=True)
inputs = params.inputs.resolve(strict=True)
output = params.out.resolve()
trace_c = params.trace.resolve(strict=True)
output.mkdir()
oracle = json.loads((inputs / 'oracle.json').read_text())
results = {}
diag = re.compile(r'(?:error|note|warning)(?:\([^)]*\))?\[([A-Z0-9-]+)\]')

def observe(directory, label, args, env=None):
    start = time.monotonic()
    p = subprocess.run(args, cwd=directory, env=env, capture_output=True, timeout=60)
    elapsed = time.monotonic() - start
    (directory / (label + '.stdout')).write_bytes(p.stdout)
    (directory / (label + '.stderr')).write_bytes(p.stderr)
    source_diagnostics = p.stderr.decode('utf-8', 'replace').splitlines()
    hits = [line for line in source_diagnostics if diag.search(line)]
    return {'exit': p.returncode, 'wall_s': round(elapsed, 6),
            'first_diagnostic': hits[0] if hits else None,
            'diagnostics': [diag.search(line)[1] for line in hits],
            'stdout_sha256': hashlib.sha256(p.stdout).hexdigest()}

for key, plan in oracle.items():
    case = inputs / (key + '.nl')
    directory = output / key
    directory.mkdir(parents=True)
    sentinel = b'track f unchanged output\n'
    generated = directory / 'out.c'
    generated.write_bytes(sentinel)
    before = generated.stat()
    row = {'source_sha256': hashlib.sha256(case.read_bytes()).hexdigest(),
           'expected': plan['language']}
    row['check'] = observe(directory, 'check', [compiler, '--check', case])
    row['emit'] = observe(directory, 'emit', [compiler, '--emit-c17-to', generated, case])
    row['audit'] = observe(directory, 'audit', [compiler, '--audit-summaries', case])
    hints = (directory / 'audit.stdout').read_text().splitlines()
    row['audit']['summary'] = next((r.get('summary') for r in map(json.loads, hints)
                                     if isinstance(r, dict) and 'summary' in r), None)
    for line in reversed(hints):
        data = json.loads(line)
        if 'compared' in data:
            row['audit']['summary'] = data
            break
    if row['emit']['exit']:
        after = generated.stat()
        row['existing_output_preserved'] = (generated.read_bytes() == sentinel
                                           and before.st_ino == after.st_ino
                                           and before.st_mtime_ns == after.st_mtime_ns)
        missing = directory / 'not-created.c'
        row['emit_absent'] = observe(directory, 'emit-absent',
                                     [compiler, '--emit-c17-to', missing, case])
        row['absent_output_preserved'] = not missing.exists()
    if row['check']['exit'] == row['emit']['exit'] == 0 and plan['language'] == 'accept':
        row['generated_sha256'] = hashlib.sha256(generated.read_bytes()).hexdigest()
        row['native'] = {}
        for opt in ('O0', 'O2'):
            program = directory / ('native-' + opt)
            cc = ['gcc-14', '-std=c17', '-pedantic-errors', '-Wall', '-Wextra', '-Werror',
                  '-' + opt, str(generated)]
            if 'trace' in plan:
                cc.extend([str(trace_c), '-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc,--wrap=free'])
            cc.extend(['-o', str(program)])
            name = 'build-' + opt
            row[name] = observe(directory, name, cc)
            if row[name]['exit'] != 0:
                continue
            for failure, expected in plan.get('trace', {'0': None}).items():
                label = f'run-{opt}-{failure}'
                row['native'][label] = observe(directory, label, [program],
                                               dict(os.environ, TRACK_F_FAIL_AT=failure))
                if expected is not None:
                    log = (directory / (label + '.stderr')).read_text().splitlines()
                    event = next((s.removeprefix('TRACK_F ') for s in log
                                  if s.startswith('TRACK_F ')), None)
                    row['native'][label].update(trace=event, trace_match=event == expected)
    results[key] = row
    print(key, row['check']['exit'], row['check']['diagnostics'], row['emit']['exit'],
          {run: (x['exit'],x.get('trace_match')) for run,x in row.get('native', {}).items()}, flush=True)
(output / 'matrix.json').write_text(json.dumps(results, indent=2) + '\n')
