"""Run the fixed M public corpus on both compiler entrances without changing inputs."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import os
import re
import subprocess
import sys

compiler, advisor, catalog, out = (Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
env = dict(os.environ, LC_ALL='C')
diagnostic = re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')
sentinel = b'F31 existing destination\n'
with catalog.open() as f:
    cases = list(csv.DictReader(f, delimiter='\t'))

def run(directory, label, argv):
    p = subprocess.run(argv, capture_output=True, env=env, timeout=60)
    (directory / (label + '.stdout')).write_bytes(p.stdout)
    (directory / (label + '.stderr')).write_bytes(p.stderr)
    m = diagnostic.search(p.stderr)
    return (p.returncode, m[1].decode() if m else '-', p.stdout)

def record(case):
    name = case['file']
    cohort = case['cohort']
    kind = case['mechanism']
    category = case['verdict']
    path = case['fixed_source'].split('/advisor-probes/compiler-677dd17f/', 1)[1]
    source = advisor / path
    result = out / cohort / kind / name
    result.mkdir(parents=True)
    target = result / 'unit.c'
    target.write_bytes(sentinel)
    before = target.stat()
    check = run(result, 'check', [compiler, '--check', source])
    c17 = run(result, 'emit', [compiler, '--emit-c17-to', target, source])
    kept = '-'
    if c17[0]:
        missing = result / 'missing.c'
        absent = run(result, 'absent', [compiler, '--emit-c17-to', missing, source])
        after = target.stat()
        kept = (after.st_ino == before.st_ino and after.st_mtime_ns == before.st_mtime_ns and
                target.read_bytes() == sentinel and absent[:2] == c17[:2] and not missing.exists())
    native = '-'
    if category == 'IN' and c17[0] == 0:
        exe = result / 'native'
        build = run(result, 'gcc', ['gcc-14', '-std=c17', '-Werror', '-Wall', '-Wextra',
                                     '-Wpedantic', '-O2', target, '-o', exe])
        if build[0]:
            native = 'build-' + str(build[0])
        else:
            native = 'run-' + str(run(result, 'native', [exe])[0])
    return (cohort, kind, name, category, *check[:2], *c17[:2], kept, native)

print('cohort\ttype\tcase\tverdict\tcheck\tcheck_first\temit\temit_first\tpreserved\tnative')
counts = Counter()
with ThreadPoolExecutor(max_workers=3) as pool:
    for row in pool.map(record, cases):
        cohort, kind, name, category, check, check_first, emit, emit_first, preserved, native = row
        counts[(category, kind, 'total')] += 1
        counts[(category, kind, 'both-accept')] += check == emit == 0
        counts[(category, kind, 'both-reject')] += check != 0 and emit != 0
        counts[(category, kind, 'preserved')] += preserved is True
        counts[(category, kind, 'native')] += native == 'run-0'
        print(*row, sep='\t', flush=True)
for key, value in sorted(counts.items()):
    print(*key, value, sep='\t', file=sys.stderr)
