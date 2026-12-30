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
controls = args.lab / 'factory-controls'
single = ('A1:1 F1', 'N1:1')
cases = [(args.lab / 'originals/owner-sums/09_open_function.nl', single)]
for name in ('forward-owner', 'direct-operand', 'separated-flow', 'other-tag'):
    cases.append((controls / f'{name}.pank', single))
cases.append((controls / 'live-outer-owner.pank',
              ('A1:1 A2:1 F2 F1', 'N1:1', 'A1:1 N2:1 F1')))
strict = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
          '-fno-builtin-malloc', '-fno-builtin-free']
print('source\tcompiler\tsanitizer\toptimization\tfailure\tobserved_trace')
with tempfile.TemporaryDirectory() as output:
    for host in (args.gcc, args.clang):
        for sanitizer in ('none', 'address,undefined'):
            instrumentation = ([] if sanitizer == 'none' else
                               [f'-fsanitize={sanitizer}', '-fno-sanitize-recover=all'])
            for level in ('-O0', '-O2'):
                for source, scenarios in cases:
                    check(args.compiler, host, strict + [level] + instrumentation,
                          source, Path(output), scenarios)
                    for failure, trace in enumerate(scenarios):
                        print(source.name, Path(host).name, sanitizer, level, failure, trace,
                              sep='\t', flush=True)
