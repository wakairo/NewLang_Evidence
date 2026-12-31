"""Compare strict C17 for zero, single and multiple executable deallocations."""
from pathlib import Path
import os
import re
import subprocess
import sys

built, prior, out, clang = (Path(a).resolve() for a in sys.argv[1:])
out.mkdir()
allocator = prior / 'tools' / 'allocator.c'
fixtures = {
    'taken': (prior / 'inputs' / 'taken-conditional-trial.pank', {'0': '', '1': ''}),
    'trial': (built / 'sources' / 'head' / 'tests' / 'p2557' / 'holding' /
              'fallible-owner-conditional-trial.pank', {'0': 'A1:1 F1', '1': 'N1:1'}),
    'two': (prior / 'inputs' / 'own-v4-left.nl', {
        '0': 'A1:1 A2:1 F2 F1', '1': 'N1:1 A2:1 F2',
        '2': 'A1:1 N2:1 F1', '3': 'N1:1 N2:1'}),
    'loop': (prior / 'inputs' / 'own-e01-visible-result.nl', {
        '0': 'A1:1 F1 A2:3x1 F2', '1': 'N1:1 A2:1 F2 A3:4x1 F3',
        '3': 'N1:1 N2:1 A3:1 F3 A4:5x1 F4',
        '7': 'N1:1 N2:1 N3:1 A4:9x1 F4'}),
}

def run(folder, name, argv, mask='0'):
    p = subprocess.run(argv, env=dict(os.environ, LC_ALL='C', F31_FAIL=mask),
                       capture_output=True, timeout=60)
    (folder / (name + '.stdout')).write_bytes(p.stdout)
    (folder / (name + '.stderr')).write_bytes(p.stderr)
    return p

print('version\tfixture\tcheck\temit\tfile_release\tlocal_release\trelease_calls\tclang\tclang_asan\tclang_runs\tasan_runs')
for side in ('prev', 'head'):
    compiler = built / f'build-{side}' / 'newlangc'
    for name, (source, traces) in fixtures.items():
        folder = out / (side + '-' + name)
        folder.mkdir()
        c = folder / 'unit.c'
        check = run(folder, 'check', [compiler, '--check', source])
        emit = run(folder, 'emit', [compiler, '--emit-c17-to', c, source])
        assert check.returncode == emit.returncode == 0, (side, name, check, emit)
        content = c.read_text()
        top = len(re.findall(r'^static void \(\*volatile nl_release_one\)\(void \*\) = free;$', content, re.M))
        live = len(re.findall(r'^ +void \(\*volatile nl_release_one\)\(void \*\) = free;$', content, re.M))
        calls = len(re.findall(r'^ +nl_release_one\(\(void \*\)', content, re.M))
        assert top == (side == 'prev'), (side, name, top)
        assert live == (calls if side == 'head' else 0), (side, name, calls, live)
        if side == 'head':
            assert len(re.findall(
                r'(?m)^( +)void \(\*volatile nl_release_one\)\(void \*\) = free;\n\1nl_release_one\(',
                content)) == calls
        assert calls > 0 if name != 'taken' else calls == 0
        build_statuses = []
        executed = []
        for mode, sanitizer in (('clang', []), ('asan', ['-fsanitize=address', '-fno-sanitize-recover=all'])):
            exe = folder / mode
            flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror', '-O2', *sanitizer]
            built_c = run(folder, mode + '-build', [
                clang, *flags, c, allocator, '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free', '-o', exe])
            broken = side == 'prev' and name == 'taken'
            assert built_c.returncode == int(broken), (side, name, mode, built_c.stderr)
            build_statuses.append(built_c.returncode)
            if broken:
                assert b"unused variable 'nl_release_one'" in built_c.stderr
                executed.append('-')
                continue
            for mask, expected in traces.items():
                trial = run(folder, mode + '-' + mask, [exe], mask)
                assert trial.returncode == 0 and not trial.stderr and (
                    ' '.join(trial.stdout.decode().split()) == expected
                ), (side, name, mode, mask, expected, trial)
            executed.append(f'{len(traces)}/{len(traces)}')
        print(side, name, check.returncode, emit.returncode, top, live, calls,
              *build_statuses, *executed, sep='\t', flush=True)
