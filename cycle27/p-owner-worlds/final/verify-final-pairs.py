"""Run all fixed accepted advisor cases with the expected actual grant traces."""
from pathlib import Path
import re
import runpy
import sys
import tempfile

lab, compiler, clang = map(Path, sys.argv[1:])
source = lab / 'advisor-probes/compiler-c7881021'
native = runpy.run_path('tests/p2557/holding.py')['native']
notes = (source / 'results/probes.txt').read_text()
rows = {}
category = None
for line in notes.splitlines():
    if line in ('## own', '## heap'):
        category = line.removeprefix('## ')
    original = re.match(r'((?:0|1)\d_[a-z_]+) old=\d+ new=0\b', line)
    if not original:
        continue
    traces = re.findall(r'\|\s*(.*?)\s+rc=0', line)
    if len(traces) != 3:
        raise RuntimeError(line)
    rows[category, original[1]] = tuple(traces)

for path in (source / 'own').glob('[01]*.nl'):
    rows.setdefault(('own', path.stem), ('A1:1 F1', 'N1:1', 'A1:1 F1'))
rows['own', '02_two_alive'] = ('A1:1 A2:1 F2 F1', 'N1:1 A2:1 F2', 'A1:1 N2:1 F1')
rows['own', '04_in_loop'] = ('A1:1 F1 A2:1 F2 A3:1 F3', 'N1:1 A2:1 F2 A3:1 F3',
                             'A1:1 F1 N2:1 A3:1 F3', 'A1:1 F1 A2:1 F2 N3:1')
rows['heap', '04_in_loop'] += ('A1:4x1 F1 A2:4x1 F2 N3:4x1',)
assert len(rows) == 35 and sum(map(len, rows.values())) == 107
print('family\tinput\tcompiler\toptimization\tsanitizer\tfailed\ttrace', flush=True)
with tempfile.TemporaryDirectory() as tmp:
    for cc in ('gcc-14', str(clang)):
        for mode in ('none', 'address,undefined'):
            for opt in ('-O0', '-O2'):
                flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
                         '-fno-builtin-malloc', '-fno-builtin-free', opt]
                if mode != 'none':
                    flags += [f'-fsanitize={mode}', '-fno-sanitize-recover=all']
                for (kind, name), traces in sorted(rows.items()):
                    native(compiler, cc, flags, source / kind / f'{name}.nl', Path(tmp), traces)
                    for failed, trace in enumerate(traces):
                        print(kind, name, Path(cc).name, opt, mode, failed, trace,
                              sep='\t', flush=True)
