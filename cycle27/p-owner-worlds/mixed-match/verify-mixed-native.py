"""Check each reached tag, its return site, cleanup, and failing allocation."""
from pathlib import Path
import runpy
import sys
import tempfile

lab, compiler, clang = map(Path, sys.argv[1:])
native = runpy.run_path('tests/p2557/holding.py')['native']
controls = lab / 'mixed-controls'
trial = ('A1:1 F1', 'N1:1')
loan = ('A1:1 A2:1 F2 F1', 'N1:1', 'A1:1 N2:1 F1')
nested = ('A1:1 F1 A2:1 A3:1 F3 F2', 'N1:1 A2:1 A3:1 F3 F2',
          'A1:1 F1 N2:1', 'A1:1 F1 A2:1 N3:1 F2')
cases = [(lab / 'runtime-controls/direct-match-mixed-return.pank', trial)]
cases += [(controls / f'{name}.pank', trial) for name in (
    'vacant-returns', 'owner-returns', 'write-vacant-returns',
    'write-owner-returns', 'both-return', 'both-normal')]
cases += [(controls / f'loan-{name}-returns.pank', loan) for name in ('vacant', 'owner')]
cases += [(controls / f'mixed-owner-return-{name}.pank', nested)
          for name in ('with-loan', 'reversed')]
print('input\tcompiler\toptimization\tsanitizer\tfailed\ttrace', flush=True)
with tempfile.TemporaryDirectory() as directory:
    for host in ('gcc-14', str(clang)):
        for sanitizer in ('none', 'address,undefined'):
            for opt in ('-O0', '-O2'):
                flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
                         '-fno-builtin-malloc', '-fno-builtin-free', opt]
                if sanitizer != 'none':
                    flags += [f'-fsanitize={sanitizer}', '-fno-sanitize-recover=all']
                for source, traces in cases:
                    native(compiler, host, flags, source, Path(directory), traces)
                    for failed, trace in enumerate(traces):
                        print(source.name, Path(host).name, opt, sanitizer, failed,
                              trace, sep='\t', flush=True)
