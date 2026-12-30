from pathlib import Path
import argparse
import runpy
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('lab', type=Path)
parser.add_argument('compiler', type=Path)
parser.add_argument('gcc')
parser.add_argument('clang')
args = parser.parse_args()
check = runpy.run_path('tests/p2557/holding.py')['native']
strict = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
          '-fno-builtin-malloc', '-fno-builtin-free']


def observations(mode, count):
    traces = []
    for failed in range(count + 1):
        steps = []
        for i in range(1, count + 1):
            steps.append(f"{'N' if failed == i else 'A'}{i}:1")
            if mode == 'sequential' and failed != i:
                steps.append(f'F{i}')
        if mode == 'simultaneous':
            steps.extend(f'F{i}' for i in range(count, 0, -1) if failed != i)
        traces.append(' '.join(steps))
    return tuple(traces)


cases = [(args.lab / 'ledger/10_open_exchange.nl',
          ('A1:1 A2:1 F1 F2', 'N1:1 A2:1 F2', 'A1:1 N2:1 F1')),
         (args.lab / 'advisor-probes/compiler-c7881021/own/15_keep_then_replace.nl',
          ('A1:1 F1', 'N1:1'))]
for mode in ('simultaneous', 'sequential'):
    for count in (1, 2, 3):
        cases.append((args.lab / 'base-scale' / f'own-{mode}-{count}.nl',
                      observations(mode, count)))
print('source\tcompiler\tsanitizer\toptimization\tfailure\tobserved_trace')
with tempfile.TemporaryDirectory() as directory:
    for host in (args.gcc, args.clang):
        for sanitizer in ('none', 'address,undefined'):
            extra = ([] if sanitizer == 'none' else
                     [f'-fsanitize={sanitizer}', '-fno-sanitize-recover=all'])
            for level in ('-O0', '-O2'):
                for source, traces in cases:
                    check(args.compiler, host, strict + extra + [level], source,
                          Path(directory), traces)
                    for failed, trace in enumerate(traces):
                        print(source.name, Path(host).name, sanitizer, level,
                              failed, trace, sep='\t', flush=True)
