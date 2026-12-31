"""Inspect the fixed inputs and test exact allocation order with multiple failure masks."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys

compiler, clang, inputs, trace, out = (Path(a).resolve() for a in sys.argv[1:])
out.mkdir()
env = dict(os.environ, LC_ALL='C')
oracle = json.loads((inputs / 'plan.json').read_text())
sentinel = b'Existing F31 output\n'
diagnostic = re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')

def run(folder, label, command, fail='0'):
    p = subprocess.run(command, capture_output=True, timeout=60, env=dict(env, F31_FAIL=fail))
    (folder / (label + '.stdout')).write_bytes(p.stdout)
    (folder / (label + '.stderr')).write_bytes(p.stderr)
    m = diagnostic.search(p.stderr)
    return p.returncode, (m[1].decode() if m else '-'), p.stdout, p.stderr

def measure(item):
    name, plan = item
    source = inputs / (name + '.nl')
    folder = out / name
    folder.mkdir()
    c = folder / 'unit.c'
    c.write_bytes(sentinel)
    old = c.stat()
    check = run(folder, 'check', [compiler, '--check', source])
    emit = run(folder, 'emit', [compiler, '--emit-c17-to', c, source])
    kept = '-'
    if emit[0]:
        other = folder / 'missing.c'
        missed = run(folder, 'absent', [compiler, '--emit-c17-to', other, source])
        after = c.stat()
        kept = (not other.exists() and missed[:2] == emit[:2] and old.st_ino == after.st_ino and
                old.st_mtime_ns == after.st_mtime_ns and c.read_bytes() == sentinel)
    purpose = ('accept' if plan['runtime'] else 'reject')
    if purpose == 'reject':
        expected = (check[:2] == emit[:2] and check[0] == 3 and
                    check[1] in plan['reject'] and kept is True)
        return (name, purpose, *check[:2], *emit[:2], kept, '-', '-', '-', expected)
    measurements = []
    modes = [('gcc', 'gcc-14', []), ('clang', clang, []),
             ('san', 'gcc-14', ['-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                                '-fno-pie', '-no-pie'])]
    for mode, cc, options in modes:
        if emit[0]:
            measurements.append('-')
            continue
        exe = folder / mode
        flags = ['-O2', '-std=c17', '-Werror', '-Wall', '-Wextra', '-Wpedantic',
                 '-fno-builtin-malloc', '-fno-builtin-free']
        rc, _, _, _ = run(folder, mode + '-build', [
            cc, *flags, *options, c, trace, '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free', '-o', exe])
        if rc:
            measurements.append('build-' + str(rc))
            continue
        count = 0
        for mask, expected in plan['runtime'].items():
            rc, _, stdout, stderr = run(folder, mode + '-' + mask, [exe], mask)
            count += (rc == 0 and not stderr and ' '.join(stdout.decode().split()) == expected)
        measurements.append(str(count) + '/' + str(len(plan['runtime'])))
    expected = check[0] == emit[0] == 0 and all(
        r == f"{len(plan['runtime'])}/{len(plan['runtime'])}" for r in measurements)
    return (name, purpose, *check[:2], *emit[:2], kept, *measurements, expected)

print('case\tpurpose\tcheck\tcheck_first\temit\temit_first\tpreserved\tgcc\tclang\tsan\tmatch')
counts = Counter()
with ThreadPoolExecutor(max_workers=3) as pool:
    for result in pool.map(measure, oracle.items()):
        counts['rows'] += 1
        counts['match'] += result[-1]
        print(*result, sep='\t', flush=True)
print(dict(counts), file=sys.stderr)
