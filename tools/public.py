"""Measure the frozen C ledger and independent allocation paths at both CLI entrances."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

compiler, public, out, clang = (Path(argument).resolve() for argument in sys.argv[1:5])
side = sys.argv[5]
out.mkdir()
sentinel = b'F: existing C17 output is preserved\n'
first_error = re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')
env = dict(os.environ, LC_ALL='C')

with (public / 'baseline.tsv').open() as file:
    expected = {row['input']: (int(row['check']), row['check-code'],
                              int(row['c17']), row['c17-code'])
                for row in csv.DictReader(file, delimiter='\t')}
with (public / 'heap-head.tsv').open() as file:
    before = {row['input']: (int(row['check']), row['check-code'],
                            int(row['c17']), row['c17-code'])
              for row in csv.DictReader(file, delimiter='\t')}
plan = json.loads((public / 'plan.json').read_text())
if side == 'head':
    expected.update(before)
    expected.update({name: (0, '-', 0, '-') for name in plan['promotions']})
for name, expectation in plan['additional'].items():
    expected[name] = tuple(expectation[side])

def run(directory, label, command, runtime=env):
    start = time.monotonic()
    result = subprocess.run(command, env=runtime, cwd=directory, capture_output=True, timeout=90)
    elapsed = time.monotonic() - start
    (directory / (label + '.stdout')).write_bytes(result.stdout)
    (directory / (label + '.stderr')).write_bytes(result.stderr)
    first = first_error.search(result.stderr)
    return {'exit': result.returncode, 'first': first[1].decode() if first else '-',
            'seconds': round(elapsed, 6)}

def execute(source):
    name = source.stem
    directory = out / name
    directory.mkdir()
    output = directory / 'out.c'
    output.write_bytes(sentinel)
    before_write = output.stat()
    check = run(directory, 'check', [compiler, '--check', source])
    emit = run(directory, 'emit', [compiler, '--emit-c17-to', output, source])
    actual = check['exit'], check['first'], emit['exit'], emit['first']
    row = {'actual': actual, 'expected': expected[name], 'match': actual == expected[name],
           'check': check, 'emit': emit, 'native': {}}
    if emit['exit']:
        now = output.stat()
        missing = directory / 'missing.c'
        absent = run(directory, 'emit-absent', [compiler, '--emit-c17-to', missing, source])
        row['preserved'] = (before_write.st_ino == now.st_ino and
                            before_write.st_mtime_ns == now.st_mtime_ns and
                            output.read_bytes() == sentinel and not missing.exists() and
                            (emit['exit'], emit['first']) == (absent['exit'], absent['first']))
        row['match'] &= row['preserved']
        return name, row

    row['generated_sha256'] = sha256(output.read_bytes()).hexdigest()
    observations = plan['allocation'].get(name)
    for key, cc, opts in (
        ('gcc-o0', 'gcc-14', ['-O0']),
        ('gcc-o2', 'gcc-14', ['-O2']),
        ('clang-o2', clang, ['-O2']),
        ('san-o2', 'gcc-14', ['-O2', '-fno-pie', '-no-pie',
                             '-fsanitize=address,undefined', '-fno-sanitize-recover=all']),
    ):
        executable = directory / key
        flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror', *opts]
        extra = ([] if observations is None else
                 [public / 'allocator.c', '-fno-builtin-malloc', '-fno-builtin-free',
                  '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free'])
        build = run(directory, key + '-build', [cc, *flags, output, *extra, '-o', executable])
        row['native'][key] = {'build': build, 'runs': []}
        if build['exit']:
            row['match'] = False
            continue
        for fault, want in enumerate(observations if observations is not None else ['']):
            label = f'{key}-run-{fault}'
            result = run(directory, label, [executable], dict(env, P2507_FAIL=str(fault)))
            trace = ' '.join((directory / (label + '.stdout')).read_text().split())
            result['trace'] = trace
            result['match'] = (result['exit'] == 0 and trace == want and
                               (directory / (label + '.stderr')).stat().st_size == 0)
            row['native'][key]['runs'].append(result)
            row['match'] &= result['match']
    return name, row

sources = sorted((public / 'inputs').glob('*.nl'))
assert set(expected) == {p.stem for p in sources}
with ThreadPoolExecutor(max_workers=3) as workers:
    measured = dict(workers.map(execute, sources))
(out / 'matrix.json').write_text(json.dumps(measured, indent=2, sort_keys=True) + '\n')
count = Counter()
print('case\tcheck\tcheck_first\temit\temit_first\tpreserved\tmatch')
for name, row in measured.items():
    check, _, emit, _ = row['actual']
    count.update({'check_accepted': check == 0, 'c17_accepted': emit == 0,
                  'passed': row['match'], 'output_preserved': row.get('preserved', False)})
    for mode, native in row['native'].items():
        count[mode + '_build'] += native['build']['exit'] == 0
        count[mode + '_native'] += len(native['runs'])
        count[mode + '_match'] += sum(r['match'] for r in native['runs'])
    print(name, *row['actual'], row.get('preserved', '-'), row['match'], sep='\t')
print(json.dumps(count, sort_keys=True), file=sys.stderr)
raise SystemExit(0 if count['passed'] == len(measured) else 1)
