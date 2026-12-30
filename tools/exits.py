"""Observe the three explicit exits with an independent post-loop result and leak variants."""
from pathlib import Path
import os
import re
import subprocess
import sys

compiler, directory, allocator, out, clang = (Path(x).resolve() for x in sys.argv[1:])
out.mkdir()
env = dict(os.environ, LC_ALL='C')
sentinel = b'F destination bytes\n'
success = 'A1:1 A2:1 F1 F2 A3:1 A4:1 F3 F4 A5:1 A6:1 F5 F6'
outer_failed = 'N1:1 A2:1 A3:1 F2 F3 A4:1 A5:1 F4 F5'
inner_failed_no_rest = 'A1:1 N2:1 F1'
inner_failed_continue = inner_failed_no_rest + ' A3:1 A4:1 F3 F4 A5:1 A6:1 F5 F6'

def run(label, command, fault=0):
    result = subprocess.run(command, capture_output=True, timeout=45,
                            env=dict(env, P2507_FAIL=str(fault)))
    (out / f'{label}.stdout').write_bytes(result.stdout)
    (out / f'{label}.stderr').write_bytes(result.stderr)
    first = re.search(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]', result.stderr)
    return result.returncode, (first[1].decode() if first else '-'), result.stdout

print('exit\tcase\tcheck\tcheck_first\temit\temit_first\tpreserved\tnative_pass\tnative_total')
for kind in ('break', 'continue', 'return'):
    for form in ('closed', 'unclosed'):
        tag = f'F-nested-{kind}' + ('-unclosed' if form == 'unclosed' else '')
        source = directory / (tag + '.nl')
        output = out / (tag + '.c')
        output.write_bytes(sentinel)
        before = output.stat()
        check = run(tag + '-check', [compiler, '--check', source])
        emit = run(tag + '-emit', [compiler, '--emit-c17-to', output, source])
        passed = total = 0
        kept = '-'
        if emit[0]:
            missing = out / (tag + '-absent.c')
            absent = run(tag + '-emit-absent', [compiler, '--emit-c17-to', missing, source])
            after = output.stat()
            kept = (not missing.exists() and absent[:2] == emit[:2] and
                    before.st_ino == after.st_ino and before.st_mtime_ns == after.st_mtime_ns and
                    output.read_bytes() == sentinel)
        else:
            for label, cc in (('gcc', 'gcc-14'), ('clang', clang)):
                program = out / (tag + '-' + label)
                code, _, _ = run(tag + '-build-' + label, [
                    cc, '-std=c17', '-Werror', '-Wall', '-Wextra', '-Wpedantic', '-O2',
                    output, allocator, '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free', '-o', program])
                if code:
                    continue
                plans = (success, outer_failed,
                         inner_failed_continue if kind == 'continue' else inner_failed_no_rest)
                for fault, expected in enumerate(plans):
                    result = run(f'{tag}-{label}-fault{fault}', [program], fault=fault)
                    passed += result[0] == 0 and ' '.join(result[2].decode().split()) == expected
                    total += 1
        print(kind, form, *check[:2], *emit[:2], kept, passed, total, sep='\t')
