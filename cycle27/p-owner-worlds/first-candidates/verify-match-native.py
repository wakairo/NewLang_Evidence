from pathlib import Path
import runpy
import sys
import tempfile

lab, m, clang = map(Path, sys.argv[1:])
native = runpy.run_path('tests/p2557/holding.py')['native']
advisor = lab / 'advisor-probes/compiler-c7881021/own'
cases = {
    'direct': [(lab / 'ledger/inline-factory-terminal.pank', 1),
               (m / 'direct-match.pank', 2), *((advisor / name, 1) for name in
                ('05_match_in_main.nl', '06_match_named.nl', '17_nested_success.nl'))],
    'unentered': [(lab / 'ledger/clause-18-1c-good.nl', 2),
                  (m / 'unentered-product.pank', 2),
                  (lab / 'unentered-controls/unentered-no-allocation.nl', 0)],
}
print('candidate\tinput\tcompiler\toptimization\tsanitizer\tfailed\ttrace', flush=True)
with tempfile.TemporaryDirectory() as out:
    for group, selected in cases.items():
        for cc in ('gcc-14', str(clang)):
            for san in ('none', 'address,undefined'):
                for level in ('-O0', '-O2'):
                    for source, size in selected:
                        traces = (f'A1:{size} F1', f'N1:{size}') if size else ('',)
                        flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
                                 '-fno-builtin-malloc', '-fno-builtin-free', level]
                        if san != 'none':
                            flags += [f'-fsanitize={san}', '-fno-sanitize-recover=all']
                        native(lab / f'newlangc-{group}-fixed', cc, flags, source, Path(out), traces)
                        for index, trace in enumerate(traces):
                            print(group, source.name, Path(cc).name, level, san, index, trace,
                                  sep='\t', flush=True)
