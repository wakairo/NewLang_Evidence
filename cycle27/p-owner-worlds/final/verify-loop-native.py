from pathlib import Path
import runpy
import sys
import tempfile

lab, compiler, clang = map(Path, sys.argv[1:]); native = runpy.run_path('tests/p2557/holding.py')['native']
focused = lab / 'loop-controls'
cases = {
    lab / 'advisor-probes/compiler-c7881021/own/04_in_loop.nl': ('A1:1 F1 A2:1 F2 A3:1 F3', 'N1:1 A2:1 F2 A3:1 F3', 'A1:1 F1 N2:1 A3:1 F3', 'A1:1 F1 A2:1 F2 N3:1'),
    focused / 'loop-closed-break.nl': ('A1:1 F1 A2:1 F2', 'N1:1 A2:1 F2', 'A1:1 F1 N2:1'),
    focused / 'loop-closed-return.nl': ('A1:1 F1 A2:1 F2', 'N1:1 A2:1 F2', 'A1:1 F1 N2:1'),
    focused / 'loop-beside-live-loan.nl': ('A1:1 A2:1 F2 A3:1 F3 F1', 'N1:1', 'A1:1 N2:1 A3:1 F3 F1', 'A1:1 A2:1 F2 N3:1 F1'),
}
print('input\tcompiler\toptimization\tsanitizer\tfailed\ttrace', flush=True)
with tempfile.TemporaryDirectory() as out:
    for host in ('gcc-14', str(clang)):
        for sanitizer in ('none', 'address,undefined'):
            for opt in ('-O0', '-O2'):
                flags = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror', '-fno-builtin-malloc', '-fno-builtin-free', opt]
                if sanitizer != 'none': flags += [f'-fsanitize={sanitizer}', '-fno-sanitize-recover=all']
                for source, traces in cases.items():
                    native(compiler, host, flags, source, Path(out), traces)
                    for failed, trace in enumerate(traces):
                        print(source.name, Path(host).name, opt, sanitizer, failed, trace, sep='\t', flush=True)
