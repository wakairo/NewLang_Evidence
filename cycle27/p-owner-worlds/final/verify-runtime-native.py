from pathlib import Path
import runpy
import sys
import tempfile

lab, m, compiler, clang = map(Path, sys.argv[1:]); native = runpy.run_path('tests/p2557/holding.py')['native']
inputs = Path('tests/p2557/holding')
advisor = lab / 'advisor-probes/compiler-c7881021'
selected = (
    (inputs / 'refused-owner-runtime.pank', ('A1:1 F1 A2:1 F2', 'N1:1 A2:1 F2', 'A1:1 F1 N2:1')),
    (inputs / 'refused-owner-caller.pank', ('A1:1 F1 A2:2 A3:2 F2 F3', 'N1:1 A2:2 A3:2 F3 F2', 'A1:1 F1 N2:2', 'A1:1 F1 A2:2 N3:2 F2')),
    (m / 'corrected-check-c17-split.pank', ('A1:1 F1 A2:2 A3:2 F2 F3', 'N1:1 A2:2 A3:2 F3 F2', 'A1:1 F1 N2:2', 'A1:1 F1 A2:2 N3:2 F2')),
    (m / 'runtime-refusal.pank', ('A1:1 F1 A2:2 F2', 'N1:1 A2:2 F2', 'A1:1 F1 N2:2')),
    (advisor / 'check-accepts-c17-refuses.nl', ('A1:1 F1 A2:2 A3:2 F2 F3',)),
    (advisor / 'own/07_error_code.nl', ('A1:1 F1', 'N1:1')),
)
print('input\tcompiler\toptimization\tsanitizer\tfailed\ttrace', flush=True)
with tempfile.TemporaryDirectory() as out:
    for cc in ('gcc-14', str(clang)):
        for san in ('none', 'address,undefined'):
            for level in ('-O0', '-O2'):
                for source, traces in selected:
                    flags = ['-std=c17','-Wall','-Wextra','-Wpedantic','-Werror', '-fno-builtin-malloc', '-fno-builtin-free', level]
                    if san != 'none':
                        flags += [f'-fsanitize={san}', '-fno-sanitize-recover=all']
                    native(compiler, cc, flags, source, Path(out), traces)
                    for index, trace in enumerate(traces):
                        print(source.name, Path(cc).name, level, san, index, trace, sep='\t', flush=True)
