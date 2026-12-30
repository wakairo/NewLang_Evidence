import argparse
from pathlib import Path
import re
import statistics
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('lab', type=Path)
parser.add_argument('compiler', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
args.output.mkdir()
original = args.lab / 'advisor-probes/compiler-c7881021'
programs = []
for family in ('heap', 'own'):
    prefix = (original / family / '00_base.nl').read_text().partition('fn main()')[0]
    for mode in ('sequential', 'simultaneous'):
        for count in (1, 2, 3):
            def open_one(i):
                return f' let c{i} = open_letter(u8(5));\n'

            def close_one(i):
                return f' let n{i} = close_letter(c{i}); assert(n{i} == u8(5) || n{i} == u8(0));\n'

            contents = (''.join(open_one(i) + close_one(i) for i in range(count))
                        if mode == 'sequential' else
                        ''.join(open_one(i) for i in range(count)) +
                        ''.join(close_one(i) for i in reversed(range(count))))
            name = f'{family}-{mode}-{count}'
            source = args.output / f'{name}.nl'
            source.write_text(prefix + 'fn main() -> unit {\n' + contents + '}\n')
            programs.append((name, source))

individual = {name: [] for name, _ in programs}
with (args.output / 'raw.tsv').open('w') as raw:
    print('case\trepetition\texit\tdiagnostic\twall_us\tuser_us\tsys_us\tmax_rss_kib', file=raw)
    for repetition in range(1, 8):
        # Reverse the order on alternate repetitions to spread host warm-up.
        for name, source in programs[::(1 if repetition % 2 else -1)]:
            trial = subprocess.run([args.lab / 'measure-process', args.compiler, '--check', source],
                                   capture_output=True, text=True, timeout=60)
            diagnostic = re.search(r'error\([^\n]+?\)\[([A-Z0-9-]+)\]', trial.stderr)
            trace = re.search(r'^@measurement\t(\d+\t\d+\t\d+\t\d+)$', trial.stderr, re.M)
            if not trace or trial.returncode not in (0, 3):
                raise SystemExit(trial.stderr)
            (args.output / f'{name}.{repetition}.stderr').write_text(trial.stderr)
            code = diagnostic[1] if diagnostic else '-'
            print(name, repetition, trial.returncode, code, trace[1], sep='\t', file=raw)
            individual[name].append((trial.returncode, code, *map(int, trace[1].split('\t'))))
print('case\texit\tdiagnostic\tmedian_wall_us\tmedian_user_us\tmedian_sys_us\tmedian_max_rss_kib\tmax_rss_kib')
for name, samples in individual.items():
    if len({sample[:2] for sample in samples}) != 1:
        raise SystemExit(f'{name}: unstable result')
    print(name, *samples[0][:2], *(int(statistics.median(sample[axis] for sample in samples))
                                   for axis in range(2, 6)),
          max(sample[5] for sample in samples), sep='\t')
