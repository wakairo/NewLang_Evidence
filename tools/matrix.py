"""Measure both public entrances, preservation, real allocation traces, and the C APIs."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys

built, clang, inputs, trace, out = (Path(a).resolve() for a in sys.argv[1:6])
side = sys.argv[6]
out.mkdir()
compiler = built / f'build-{side}' / 'newlangc'
include = built / 'sources' / side / 'include'
env = dict(os.environ, LC_ALL='C')
plan = json.loads((inputs / 'plan.json').read_text())
err = re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')

def run(folder, name, command, mask='0'):
    p = subprocess.run(command, env=dict(env, F31_FAIL=mask), capture_output=True, timeout=70)
    (folder / (name + '.stdout')).write_bytes(p.stdout)
    (folder / (name + '.stderr')).write_bytes(p.stderr)
    match = err.search(p.stderr)
    return p.returncode, match[1].decode() if match else '-', p.stdout, p.stderr

def measure(item):
    name, want = item
    source = inputs / (name + '.nl')
    folder = out / name
    folder.mkdir()
    target = folder / 'out.c'
    header = folder / 'out.h'
    sentinel = b'F2656 source destination\n'
    entry = want['entry']
    if entry != 'u8':
        destinations = [target, header] if entry == 'library' else [target]
        targets = {f: sentinel + f.suffix.encode() for f in destinations}
        for f, t in targets.items(): f.write_bytes(t)
        old = {f: f.stat() for f in targets}
        command = (['--emit-c-library', target.with_suffix('')] if entry == 'library'
                   else ['--emit-c17-to', target])
        missing = folder / 'missing'
        absent = (['--emit-c-library', missing] if entry == 'library'
                  else ['--emit-c17-to', missing.with_suffix('.c')])
    else:
        command = ['--experimental-c17-u8-export', want['symbol']]
    checked = run(folder, 'check', [compiler, '--check', source])
    emitted = run(folder, 'emit', [compiler, *command, source])
    match = [*checked[:2], *emitted[:2]] == want['expected'][side]
    preserved = '-'
    if emitted[0]:
        if entry == 'u8':
            preserved = not emitted[2]
        else:
            repeated = run(folder, 'absent', [compiler, *absent, source])
            preserved = (not emitted[2] and not repeated[2] and emitted[:2] == repeated[:2] and
                         not any(missing.with_suffix(ext).exists() for ext in ('.c', '.h')) and
                         all(f.read_bytes() == stash and f.stat().st_ino == old[f].st_ino and
                             f.stat().st_mtime_ns == old[f].st_mtime_ns
                             for f, stash in targets.items()))
        match &= preserved
    results = []
    traces = want['native']
    if entry != 'main' and not emitted[0]:
        api = folder / 'call.c'
        if entry == 'library':
            api.write_text('#include "out.h"\nint main(void) { return echo_u8(37) != 37; }\n')
        else:
            target.write_bytes(emitted[2])
            api.write_text('#include "newlang/experimental_c17_u8_export_v0.h"\n'
                           'int main(void) { return newlang_c17_u8_export_v0() != 23; }\n')
        traces = {'0': ''}
    for mode, cc, extra in [
        ('gcc', 'gcc-14', []), ('clang', clang, []),
        ('san', 'gcc-14', ['-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                           '-fno-pie', '-no-pie']),
    ]:
        if emitted[0] or traces is None:
            results.append('-')
            continue
        exe = folder / mode
        source_files = ([target, trace, '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free']
                        if entry == 'main' else [target, api, '-I', include])
        flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror', '-O2',
                 '-fno-builtin-malloc', '-fno-builtin-free']
        linked = run(folder, mode + '-build', [cc, *flags, *extra, *source_files, '-o', exe])
        if linked[0]:
            results.append('build-' + str(linked[0]))
            match = False
            continue
        hits = 0
        for mask, expected in traces.items():
            rc, _, stdout, stderr = run(folder, mode + '-' + mask, [exe], mask)
            hits += rc == 0 and not stderr and ' '.join(stdout.decode().split()) == expected
        results.append(f'{hits}/{len(traces)}')
        match &= hits == len(traces)
    return name, entry, *checked[:2], *emitted[:2], preserved, *results, match

print('case\tentry\tcheck\tcheck_first\temit\temit_first\tprotected\tgcc_native\tclang_native\tsan_native\tmatch')
count = Counter()
with ThreadPoolExecutor(max_workers=3) as pool:
    for row in pool.map(measure, plan.items()):
        count['rows'] += 1
        count['match'] += row[-1]
        print(*row, sep='\t', flush=True)
print(dict(count), file=sys.stderr)
