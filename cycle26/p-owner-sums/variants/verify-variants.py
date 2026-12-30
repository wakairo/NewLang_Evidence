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
check = runpy.run_path('tests/p2557/holding.py')
cases = []
for source in ('01_third_copy_variant.nl', '03_two_owner_variants.nl',
               'copy-actual.pank', 'second-owner-actual.pank'):
    folder = 'owner-extra-variants' if source.endswith('.pank') else 'originals/owner-sums'
    cases.append((args.lab / folder / source, check['two_allocation_traces'](1)))
for source in ('c_fill_returns_sum.nl', 'd_wrap.nl'):
    cases.append((args.lab / 'originals/controls' / source, ('A1:1 F1', 'N1:1')))
cases.append((Path('tests/p2557/holding/owner-variants.pank'),
              ('A1:1 F1 A2:2 F2', 'N1:1 A2:2 F2', 'A1:1 F1 N2:2')))
strict = ['-std=c17', '-Wall', '-Wextra', '-Wpedantic', '-Werror',
          '-fno-builtin-malloc', '-fno-builtin-free']
print('source\tcompiler\tsanitizer\toptimization\tobservations')
with tempfile.TemporaryDirectory() as output:
    for host in (args.gcc, args.clang):
        for sanitizer in ('none', 'address,undefined'):
            instrumentation = ([] if sanitizer == 'none' else
                               [f'-fsanitize={sanitizer}', '-fno-sanitize-recover=all'])
            for level in ('-O0', '-O2'):
                for source, scenarios in cases:
                    check['native'](args.compiler, host, strict + [level] + instrumentation,
                                    source, Path(output), scenarios)
                    print(source.name, Path(host).name, sanitizer, level, len(scenarios),
                          sep='\t', flush=True)
