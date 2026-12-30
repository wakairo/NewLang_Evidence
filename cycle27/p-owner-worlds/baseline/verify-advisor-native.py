import argparse
from pathlib import Path
import re
import runpy
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('lab', type=Path)
parser.add_argument('compiler', type=Path)
parser.add_argument('host')
args = parser.parse_args()
fixed = args.lab / 'advisor-probes/compiler-c7881021'
native = runpy.run_path('tests/p2557/holding.py')['native']
family = None
count = 0
with tempfile.TemporaryDirectory() as directory:
    for line in (fixed / 'results/probes.txt').read_text().splitlines():
        if line.startswith('## '):
            for choice in ('own','heap'):
                if choice in line:
                    family = choice
                    break
        accepted = re.match(r'((?:0|1)\d_[a-z_]+) old=\d+ new=0\b', line)
        if not accepted:
            continue
        raw = re.findall(r'\|\s*(.*?)\s+rc=(\d+)', line)
        if not family or len(raw) != 3 or any(exit != '0' for _, exit in raw):
            raise SystemExit(line)
        source = fixed / family / (accepted[1] + '.nl')
        flags = ['-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',
                 '-fno-builtin-malloc','-fno-builtin-free']
        expected = tuple(trace.strip() for trace, _ in raw)
        for optimization in ('-O0','-O2'):
            native(args.compiler, args.host, flags+[optimization], source, Path(directory), expected)
            for failed, trace in enumerate(expected):
                print(family, source.name, optimization, failed, trace, sep='\t', flush=True)
                count += 1
if count != 138:
    raise SystemExit(f'expected 138 fixed normal results, observed {count}')
